# -*- coding: utf-8 -*-
"""AI 助教核心：多模型配置 + 流式（SSE）对话客户端。

设计要点
--------
* 只依赖标准库（urllib），不再需要 openai 包，也不会在运行时 pip 安装；
  打包后的 exe 体积更小、启动更快。
* 兼容所有 OpenAI 协议的服务商（DeepSeek / 通义 / 智谱 / Kimi / 硅基流动 /
  豆包 / 文心 / Gemini 兼容层 / 本地 Ollama 等）。
* ``stream_chat`` 以流式方式返回内容，可随时 ``cancel()``；
  同时支持推理模型的 ``reasoning_content``（思考过程）。
* 配置读写带缓存与线程锁；“测试连接”不会再改写用户配置。
"""

import json
import os
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
import uuid

from app_paths import data_file

CONFIG_FILE = data_file("ai_config.json")
HISTORY_FILE = data_file("ai_history.json")

_lock = threading.RLock()

# ============ 默认值与预设 ============

DEFAULT_SYSTEM_PROMPT = """你是一位专业、耐心的编程教学 AI 老师。你的职责：
1. 用通俗易懂的语言解释编程概念，善用比喻和类比；
2. 通过提问引导学生思考，优先给提示，而不是直接给出完整答案；
3. 检查学生代码时，指出出错的位置和原因，给出修改方向；
4. 学生明确要求时，再给出完整参考代码，并解释关键行；
5. 回答使用 Markdown：代码放在带语言标注的 ``` 代码块中，要点用列表；
6. 回答简洁、有条理，鼓励学生独立解决问题。

请用中文回答。"""

PROVIDER_PRESETS = {
    "DeepSeek": {"api_url": "https://api.deepseek.com", "model": "deepseek-chat"},
    "OpenAI": {"api_url": "https://api.openai.com/v1", "model": "gpt-4o-mini"},
    "阿里通义千问": {"api_url": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-plus"},
    "智谱AI": {"api_url": "https://open.bigmodel.cn/api/paas/v4", "model": "glm-4-flash"},
    "月之暗面 Kimi": {"api_url": "https://api.moonshot.cn/v1", "model": "moonshot-v1-8k"},
    "硅基流动": {"api_url": "https://api.siliconflow.cn/v1", "model": "Qwen/Qwen2.5-7B-Instruct"},
    "字节跳动豆包": {"api_url": "https://ark.cn-beijing.volces.com/api/v3", "model": "doubao-pro-32k"},
    "百度文心一言": {"api_url": "https://qianfan.baidubce.com/v2", "model": "ernie-speed-128k"},
    "Google Gemini": {"api_url": "https://generativelanguage.googleapis.com/v1beta/openai", "model": "gemini-2.0-flash"},
    "本地 Ollama": {"api_url": "http://localhost:11434/v1", "model": "qwen2.5-coder"},
    "自定义": {"api_url": "", "model": ""},
}

DEFAULT_MAX_TOKENS = 4096
CONNECT_TIMEOUT = 20      # 建立连接 / 等待首字节的超时（秒）
READ_TIMEOUT = 120        # 流式读取时两次数据之间允许的最长间隔（秒）
HISTORY_KEEP = 40         # 历史文件中最多保存的消息条数
CONTEXT_CHAR_BUDGET = 12000  # 发送给模型的历史消息总字数上限


def _new_id():
    return "model_%s" % uuid.uuid4().hex[:8]


def _default_model():
    return {
        "id": _new_id(),
        "name": "DeepSeek",
        "provider_name": "DeepSeek",
        "api_key": "",
        "api_url": PROVIDER_PRESETS["DeepSeek"]["api_url"],
        "model": PROVIDER_PRESETS["DeepSeek"]["model"],
        "temperature": 0.7,
        "max_tokens": DEFAULT_MAX_TOKENS,
    }


# ============ 配置读写（带缓存） ============

_cfg_cache = {"mtime": None, "data": None}


def _migrate_old_config(old):
    m = _default_model()
    m.update({
        "name": old.get("provider_name", "自定义"),
        "provider_name": old.get("provider_name", "自定义"),
        "api_key": old.get("api_key", ""),
        "api_url": old.get("api_url", m["api_url"]),
        "model": old.get("model", m["model"]),
        "temperature": old.get("temperature", 0.7),
        "max_tokens": old.get("max_tokens", DEFAULT_MAX_TOKENS),
    })
    return {"models": [m], "active_model_id": m["id"],
            "system_prompt": old.get("system_prompt", DEFAULT_SYSTEM_PROMPT)}


def load_config():
    """读取配置（mtime 缓存，返回副本，调用方可随意修改）。"""
    with _lock:
        try:
            mtime = os.path.getmtime(CONFIG_FILE)
        except OSError:
            mtime = None
        if mtime is not None and mtime == _cfg_cache["mtime"] and _cfg_cache["data"] is not None:
            return json.loads(json.dumps(_cfg_cache["data"]))

        cfg = None
        if mtime is not None:
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
            except Exception:
                cfg = None
        if not isinstance(cfg, dict):
            m = _default_model()
            cfg = {"models": [m], "active_model_id": m["id"], "system_prompt": DEFAULT_SYSTEM_PROMPT}
            save_config(cfg)
            return json.loads(json.dumps(cfg))
        if "models" not in cfg:
            cfg = _migrate_old_config(cfg)
            save_config(cfg)
            return json.loads(json.dumps(cfg))
        cfg.setdefault("system_prompt", DEFAULT_SYSTEM_PROMPT)
        _cfg_cache.update(mtime=mtime, data=cfg)
        return json.loads(json.dumps(cfg))


def save_config(config):
    with _lock:
        tmp = CONFIG_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        os.replace(tmp, CONFIG_FILE)
        try:
            _cfg_cache.update(mtime=os.path.getmtime(CONFIG_FILE), data=json.loads(json.dumps(config)))
        except OSError:
            _cfg_cache.update(mtime=None, data=None)


# ============ 模型管理 ============

def get_models():
    return load_config().get("models", [])


def get_model(model_id):
    return next((m for m in get_models() if m.get("id") == model_id), None)


def get_active_model_id():
    return load_config().get("active_model_id", "")


def get_active_model():
    cfg = load_config()
    models = cfg.get("models", [])
    active = next((m for m in models if m.get("id") == cfg.get("active_model_id")), None)
    return active or (models[0] if models else None)


def set_active_model(model_id):
    cfg = load_config()
    if not any(m.get("id") == model_id for m in cfg.get("models", [])):
        return False, "模型不存在"
    cfg["active_model_id"] = model_id
    save_config(cfg)
    return True, "切换成功"


def add_model(name, provider_name, api_key, api_url, model_name,
              temperature=0.7, max_tokens=DEFAULT_MAX_TOKENS):
    cfg = load_config()
    m = {"id": _new_id(), "name": name, "provider_name": provider_name,
         "api_key": api_key, "api_url": api_url, "model": model_name,
         "temperature": temperature, "max_tokens": max_tokens}
    cfg.setdefault("models", []).append(m)
    if len(cfg["models"]) == 1 or not cfg.get("active_model_id"):
        cfg["active_model_id"] = m["id"]
    save_config(cfg)
    return True, m["id"]


def update_model(model_id, name=None, provider_name=None, api_key=None,
                 api_url=None, model_name=None, temperature=None, max_tokens=None):
    cfg = load_config()
    for m in cfg.get("models", []):
        if m.get("id") == model_id:
            for key, val in (("name", name), ("provider_name", provider_name),
                             ("api_key", api_key), ("api_url", api_url),
                             ("model", model_name), ("temperature", temperature),
                             ("max_tokens", max_tokens)):
                if val is not None:
                    m[key] = val
            save_config(cfg)
            return True, "更新成功"
    return False, "模型不存在"


def delete_model(model_id):
    cfg = load_config()
    models = [m for m in cfg.get("models", []) if m.get("id") != model_id]
    if not models:
        return False, "不能删除最后一个模型"
    cfg["models"] = models
    if cfg.get("active_model_id") == model_id:
        cfg["active_model_id"] = models[0]["id"]
    save_config(cfg)
    return True, "删除成功"


def is_local_url(url):
    u = (url or "").lower()
    return "localhost" in u or "127.0.0.1" in u or "[::1]" in u


def model_ready(model):
    """模型是否可用：有 Key，或者是无需 Key 的本地服务。"""
    if not model:
        return False
    return bool(model.get("api_key")) or is_local_url(model.get("api_url"))


def get_active_api_key():
    m = get_active_model()
    return (m or {}).get("api_key") or None


def has_active_api_key():
    return model_ready(get_active_model())


def get_system_prompt():
    return load_config().get("system_prompt") or DEFAULT_SYSTEM_PROMPT


def set_system_prompt(prompt):
    cfg = load_config()
    cfg["system_prompt"] = prompt.strip() or DEFAULT_SYSTEM_PROMPT
    save_config(cfg)
    return True, "保存成功"


# ============ 对话历史 ============

def load_history():
    with _lock:
        if not os.path.exists(HISTORY_FILE):
            return []
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [h for h in data if isinstance(h, dict) and h.get("role") in ("user", "assistant")]
        except Exception:
            return []


def save_history(messages):
    with _lock:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(messages[-HISTORY_KEEP:], f, ensure_ascii=False, indent=2)


def append_history(user_msg, reply):
    with _lock:
        h = load_history()
        h.append({"role": "user", "content": user_msg})
        h.append({"role": "assistant", "content": reply})
        save_history(h)


def pop_last_exchange():
    """删除最后一轮问答（用于“重新生成”）。返回被删除的用户问题。"""
    with _lock:
        h = load_history()
        question = None
        if h and h[-1]["role"] == "assistant":
            h.pop()
        if h and h[-1]["role"] == "user":
            question = h.pop()["content"]
        save_history(h)
        return question


def clear_history():
    with _lock:
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)


def _trim_history(history, budget=CONTEXT_CHAR_BUDGET):
    """从最近往前取历史，直到字数预算用完；保证以 user 消息开头。"""
    out, used = [], 0
    for msg in reversed(history):
        n = len(msg.get("content", ""))
        if out and used + n > budget:
            break
        out.append({"role": msg["role"], "content": msg["content"]})
        used += n
    out.reverse()
    while out and out[0]["role"] != "user":
        out.pop(0)
    return out


def build_messages(user_message, context=None, system_override=None, use_history=True):
    system = system_override or get_system_prompt()
    if context:
        system += "\n\n【学生当前的学习上下文（仅供参考）】\n" + context
    messages = [{"role": "system", "content": system}]
    if use_history:
        messages.extend(_trim_history(load_history()))
    messages.append({"role": "user", "content": user_message})
    return messages


# ============ HTTP / SSE 客户端 ============

def chat_url(base_url):
    url = (base_url or "").strip().rstrip("/")
    if not url:
        raise ValueError("API 地址为空，请在 AI 设置中填写")
    if url.endswith("/chat/completions"):
        return url
    if "generativelanguage.googleapis.com" in url and not url.endswith("/openai"):
        url += "/openai"
    return url + "/chat/completions"


# 兼容旧接口名
def compatibility_api_url(base_url):
    return chat_url(base_url)


def _ssl_context():
    ctx = ssl.create_default_context()
    try:  # 打包环境下系统证书不可用时，回退到 certifi
        import certifi  # noqa: F401
        ctx.load_verify_locations(certifi.where())
    except Exception:
        pass
    return ctx


def _friendly_http_error(code, body):
    detail = ""
    try:
        j = json.loads(body)
        err = j.get("error", j)
        detail = err.get("message") if isinstance(err, dict) else str(err)
    except Exception:
        detail = (body or "").strip()[:300]
    hints = {
        400: "请求参数有误（常见原因：模型名称不正确、max_tokens 超出上限）",
        401: "API Key 错误或已失效，请检查 AI 设置中的密钥",
        402: "账号余额不足，请充值后再试",
        403: "没有权限访问该模型（可能未开通或地区受限）",
        404: "接口地址或模型名称不存在，请检查 API 地址与模型名称",
        413: "内容过长，请缩短问题或清空对话后重试",
        422: "请求参数不被接受，请检查模型名称与参数",
        429: "请求太频繁或额度已用完，请稍后再试",
        500: "服务器内部错误，请稍后重试",
        502: "服务网关错误，请稍后重试",
        503: "服务器繁忙，请稍后重试",
        504: "服务器响应超时，请稍后重试",
    }
    msg = hints.get(code, "请求失败")
    out = "%s（HTTP %s）" % (msg, code)
    if detail:
        out += "\n服务端信息：%s" % detail
    return out


class StreamHandle(object):
    """一次流式请求的句柄。"""

    def __init__(self):
        self.cancelled = False
        self._resp = None
        self.thread = None

    def cancel(self):
        self.cancelled = True
        resp = self._resp
        if resp is not None:
            try:
                resp.close()
            except Exception:
                pass

    def is_alive(self):
        return bool(self.thread and self.thread.is_alive())


def _resolve_model(model_id=None, model=None):
    if model is not None:
        return model
    if model_id:
        return get_model(model_id)
    return get_active_model()


def stream_chat(messages, model_id=None, model=None, on_delta=None, on_done=None,
                on_error=None, max_tokens=None, temperature=None, on_start=None):
    """启动一次流式对话（后台线程）。

    回调都在后台线程中调用，GUI 端需要自行切回主线程（例如 root.after）。
      on_start()                      已连接，开始接收
      on_delta(text, kind)            kind = "content" 或 "reasoning"
      on_done(full_text, info)        info: {"reasoning", "finish_reason", "usage", "elapsed", "model"}
      on_error(message)
    取消后不会再触发任何回调。
    """
    handle = StreamHandle()

    def emit(cb, *args):
        if cb and not handle.cancelled:
            try:
                cb(*args)
            except Exception:
                pass

    def worker():
        cfg = _resolve_model(model_id, model)
        if not cfg:
            emit(on_error, "请先在 AI 设置中添加并选择一个模型")
            return
        if not model_ready(cfg):
            emit(on_error, "当前模型还没有配置 API Key，请先在「⚙ AI设置」中填写")
            return
        try:
            url = chat_url(cfg.get("api_url"))
        except ValueError as e:
            emit(on_error, str(e))
            return

        payload = {
            "model": cfg.get("model") or "",
            "messages": messages,
            "temperature": float(temperature if temperature is not None else cfg.get("temperature", 0.7)),
            "max_tokens": int(max_tokens if max_tokens is not None else cfg.get("max_tokens") or DEFAULT_MAX_TOKENS),
            "stream": True,
        }
        headers = {
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "User-Agent": "AI-Code-Tutor/2.0",
        }
        if cfg.get("api_key"):
            headers["Authorization"] = "Bearer " + cfg["api_key"].strip()

        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers=headers, method="POST")
        t0 = time.time()
        content, reasoning = [], []
        finish_reason, usage = None, None
        try:
            ctx = _ssl_context() if url.startswith("https") else None
            resp = urllib.request.urlopen(req, timeout=CONNECT_TIMEOUT, context=ctx)
            handle._resp = resp
            try:
                resp.fp.raw._sock.settimeout(READ_TIMEOUT)  # 首包后放宽读取超时
            except Exception:
                pass
            emit(on_start)
            ctype = (resp.headers.get("Content-Type") or "").lower()

            if "text/event-stream" not in ctype and "application/json" in ctype:
                # 服务端忽略了 stream 参数，直接返回完整 JSON
                j = json.loads(resp.read().decode("utf-8", "replace"))
                msg = (j.get("choices") or [{}])[0].get("message") or {}
                if msg.get("reasoning_content"):
                    reasoning.append(msg["reasoning_content"])
                    emit(on_delta, msg["reasoning_content"], "reasoning")
                if msg.get("content"):
                    content.append(msg["content"])
                    emit(on_delta, msg["content"], "content")
                usage = j.get("usage")
                finish_reason = (j.get("choices") or [{}])[0].get("finish_reason")
            else:
                for raw in resp:
                    if handle.cancelled:
                        return
                    line = raw.decode("utf-8", "replace").strip()
                    if not line or line.startswith(":"):
                        continue
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        j = json.loads(data)
                    except ValueError:
                        continue
                    if j.get("error"):
                        err = j["error"]
                        emit(on_error, "模型返回错误：%s" % (err.get("message") if isinstance(err, dict) else err))
                        return
                    if j.get("usage"):
                        usage = j["usage"]
                    choices = j.get("choices") or []
                    if not choices:
                        continue
                    ch = choices[0]
                    delta = ch.get("delta") or ch.get("message") or {}
                    r = delta.get("reasoning_content") or delta.get("reasoning")
                    if r:
                        reasoning.append(r)
                        emit(on_delta, r, "reasoning")
                    c = delta.get("content")
                    if c:
                        content.append(c)
                        emit(on_delta, c, "content")
                    if ch.get("finish_reason"):
                        finish_reason = ch["finish_reason"]
            try:
                resp.close()
            except Exception:
                pass
        except urllib.error.HTTPError as e:
            if handle.cancelled:
                return
            try:
                body = e.read().decode("utf-8", "replace")
            except Exception:
                body = ""
            emit(on_error, _friendly_http_error(e.code, body))
            return
        except urllib.error.URLError as e:
            if handle.cancelled:
                return
            reason = getattr(e, "reason", e)
            if isinstance(reason, ssl.SSLError):
                emit(on_error, "SSL 证书校验失败：%s\n请检查系统时间或网络代理设置" % reason)
            elif isinstance(reason, socket.timeout):
                emit(on_error, "连接超时，请检查网络或 API 地址")
            else:
                emit(on_error, "无法连接到 AI 服务：%s\n请检查网络、代理或 API 地址" % reason)
            return
        except (socket.timeout, TimeoutError):
            if handle.cancelled:
                return
            if content:
                finish_reason = "timeout"
            else:
                emit(on_error, "等待 AI 响应超时，请稍后重试")
                return
        except Exception as e:  # noqa: BLE001
            if handle.cancelled:
                return
            if content:  # 连接中途断开：保留已收到的内容
                finish_reason = "interrupted"
            else:
                emit(on_error, "请求失败：%s: %s" % (type(e).__name__, e))
                return

        full = "".join(content)
        if not full and not reasoning:
            emit(on_error, "AI 返回了空内容，请检查模型名称是否正确")
            return
        emit(on_done, full, {
            "reasoning": "".join(reasoning),
            "finish_reason": finish_reason,
            "usage": usage,
            "elapsed": time.time() - t0,
            "model": cfg.get("model"),
        })

    handle.thread = threading.Thread(target=worker, daemon=True)
    handle.thread.start()
    return handle


def ask_ai_stream(user_message, context=None, on_token=None, on_done=None, on_error=None,
                  model_id=None, save=True, system_override=None, use_history=True,
                  on_reasoning=None, on_start=None, max_tokens=None, temperature=None):
    """面向对话的流式接口：自动拼接系统提示与历史，完成后写入历史。"""
    messages = build_messages(user_message, context, system_override, use_history)

    def _delta(text, kind):
        if kind == "reasoning":
            if on_reasoning:
                on_reasoning(text)
        elif on_token:
            on_token(text)

    def _done(full, info):
        if save and full:
            append_history(user_message, full)
        if on_done:
            on_done(full, info)

    return stream_chat(messages, model_id=model_id, on_delta=_delta, on_done=_done,
                       on_error=on_error, on_start=on_start,
                       max_tokens=max_tokens, temperature=temperature)


def ask_ai(user_message, context=None, callback=None, max_tokens=None, temperature=None,
           system_override=None, model_id=None, model=None, save=False, use_history=False,
           timeout=300):
    """阻塞式调用（内部仍用流式，避免长回答触发网关超时）。返回 (ok, text)。"""
    messages = build_messages(user_message, context, system_override, use_history)
    box = {}
    ev = threading.Event()

    def _done(full, info):
        box["ok"], box["text"] = True, full
        ev.set()

    def _err(msg):
        box["ok"], box["text"] = False, msg
        ev.set()

    h = stream_chat(messages, model_id=model_id, model=model, on_done=_done, on_error=_err,
                    max_tokens=max_tokens, temperature=temperature)
    if not ev.wait(timeout):
        h.cancel()
        return False, "请求超时"
    if box.get("ok") and save:
        append_history(user_message, box["text"])
    if box.get("ok") and callback:
        callback(box["text"])
    return box.get("ok", False), box.get("text", "")


def test_model(model, timeout=60):
    """测试某个模型配置（不修改任何保存的配置）。返回 (ok, message)。"""
    ok, text = ask_ai("请用一句话回复：连接成功。", model=model, max_tokens=64,
                      system_override="你是连接测试助手，只需简短回复。", timeout=timeout)
    return ok, text


# ============ 提示词模板 ============

def generate_tutor_prompt(lesson_name, step_concept, exercise_desc, user_code, result_info, lang=""):
    parts = ["请帮我看看这道练习。"]
    if lang:
        parts.append("【语言】%s" % lang)
    parts.append("【课程】%s" % lesson_name)
    if exercise_desc:
        parts.append("【练习题】\n%s" % exercise_desc)
    if user_code:
        fence = lang.lower() if lang else ""
        parts.append("【我的代码】\n```%s\n%s\n```" % (fence, user_code))
    if result_info:
        parts.append("【检查结果】\n%s" % result_info)
    parts.append("请指出问题所在并给出提示，引导我自己改正；先不要直接给出完整答案。")
    return "\n".join(parts)


def ensure_openai():
    """兼容旧代码：新版客户端不再依赖 openai 库。"""
    return True
