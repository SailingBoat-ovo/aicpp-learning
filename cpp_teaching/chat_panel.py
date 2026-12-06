# -*- coding: utf-8 -*-
"""可嵌入主窗口的 AI 助教对话面板（流式输出）。

* 逐字流式显示，Markdown 实时渲染（代码块、列表、粗体……）
* 支持推理模型的“思考过程”（可展开 / 收起）
* 随时“停止生成”，支持“重新生成”
* 代码块一键复制 / 插入到练习编辑器
* 自动附带当前课程、练习、代码作为上下文（可关闭）
"""

import queue
import time
import tkinter as tk
from tkinter import ttk

import ai_tutor
import md_render
from md_render import UI_FONT

QUICK_PROMPTS = [
    ("💡 讲解知识点", "请用通俗的语言和一个生活中的比喻，讲解本节的核心知识点，并举一个简单例子。"),
    ("🔍 我的代码哪错了", "请检查我当前的代码，指出错误位置和原因，给出修改提示（先不要给完整答案）。"),
    ("🪜 给我一点提示", "这道练习我没有思路，请给我一个循序渐进的提示，只说第一步该怎么做。"),
    ("📝 出一道同类题", "请根据本节知识点，再出一道难度相近的练习题（附样例输入输出，不要给答案）。"),
]


class ChatPanel(tk.Frame):
    POLL_MS = 30

    def __init__(self, master, get_context=None, insert_code=None, on_close=None,
                 open_settings=None, **kw):
        kw.setdefault("bg", "#ffffff")
        super().__init__(master, **kw)
        self.get_context = get_context
        self.insert_code = insert_code
        self.on_close = on_close
        self.open_settings = open_settings

        self.messages = []          # {role, content, reasoning, error, info, show_reasoning}
        self.handle = None
        self.queue = queue.Queue()
        self._current = None        # 正在生成的消息
        self._dirty = False
        self._last_render = 0.0
        self._t0 = 0.0
        self._question = None
        self._model_map = {}

        self._build()
        self.refresh_models()
        self._load_history()

    # ------------------------------------------------------------------ UI
    def _build(self):
        head = tk.Frame(self, bg="#f6f8fa", padx=8, pady=6)
        head.pack(fill=tk.X)
        tk.Label(head, text="🤖 AI 助教", font=(UI_FONT, 11, "bold"), bg="#f6f8fa",
                 fg="#0b57d0").pack(side=tk.LEFT)
        if self.on_close:
            close = tk.Label(head, text="✕", font=(UI_FONT, 11), bg="#f6f8fa", fg="#6e7781",
                             cursor="hand2", padx=4)
            close.pack(side=tk.RIGHT)
            close.bind("<Button-1>", lambda e: self.on_close())
        ttk.Button(head, text="清空", width=5, command=self.clear).pack(side=tk.RIGHT, padx=2)

        row = tk.Frame(self, bg="#f6f8fa", padx=8)
        row.pack(fill=tk.X)
        tk.Label(row, text="模型", font=(UI_FONT, 9), bg="#f6f8fa", fg="#6e7781").pack(side=tk.LEFT)
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(row, textvariable=self.model_var, state="readonly", width=24)
        self.model_combo.pack(side=tk.LEFT, padx=(4, 6), pady=(0, 6), fill=tk.X, expand=True)
        if self.open_settings:
            ttk.Button(row, text="⚙", width=3, command=self.open_settings).pack(side=tk.LEFT, pady=(0, 6))

        self.ctx_var = tk.BooleanVar(value=True)
        ctx = tk.Frame(self, bg="#f6f8fa", padx=8)
        ctx.pack(fill=tk.X)
        tk.Checkbutton(ctx, text="附带当前课程与代码作为上下文", variable=self.ctx_var,
                       font=(UI_FONT, 9), bg="#f6f8fa", activebackground="#f6f8fa",
                       fg="#57606a").pack(side=tk.LEFT, pady=(0, 4))
        tk.Frame(self, height=1, bg="#d0d7de").pack(fill=tk.X)

        # 输入区（先 pack 到底部，保证总是可见）
        bottom = tk.Frame(self, bg="#ffffff", padx=8, pady=6)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)

        chips = tk.Frame(bottom, bg="#ffffff")
        chips.pack(fill=tk.X, pady=(0, 4))
        for i, (label, prompt) in enumerate(QUICK_PROMPTS):
            c = tk.Label(chips, text=label, font=(UI_FONT, 8), bg="#eef4ff", fg="#0b57d0",
                         padx=6, pady=2, cursor="hand2")
            c.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
            c.bind("<Button-1>", lambda e, p=prompt: self.ask(p))
        chips.columnconfigure(0, weight=1)
        chips.columnconfigure(1, weight=1)

        box = tk.Frame(bottom, bg="#d0d7de", padx=1, pady=1)
        box.pack(fill=tk.X)
        self.input = tk.Text(box, height=3, wrap=tk.WORD, font=(UI_FONT, 10), relief=tk.FLAT,
                             padx=8, pady=6, undo=True)
        self.input.pack(fill=tk.X)
        self.input.bind("<Return>", self._on_enter)
        self.input.bind("<Control-Return>", lambda e: (self.send(), "break")[1])
        self.input.bind("<Escape>", lambda e: self.stop())

        actions = tk.Frame(bottom, bg="#ffffff")
        actions.pack(fill=tk.X, pady=(6, 0))
        tk.Label(actions, text="Enter 发送 · Shift+Enter 换行 · Esc 停止", font=(UI_FONT, 8),
                 bg="#ffffff", fg="#8c959f").pack(side=tk.LEFT)
        self.send_btn = ttk.Button(actions, text="发送 ➤", width=9, command=self._send_or_stop)
        self.send_btn.pack(side=tk.RIGHT)
        self.regen_btn = ttk.Button(actions, text="↻ 重新生成", width=10, command=self.regenerate)
        self.regen_btn.pack(side=tk.RIGHT, padx=4)

        self.status = tk.Label(self, text="", font=(UI_FONT, 8), bg="#ffffff", fg="#6e7781",
                               anchor=tk.W, padx=10)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        # 对话记录
        body = tk.Frame(self, bg="#ffffff")
        body.pack(fill=tk.BOTH, expand=True)
        self.text = tk.Text(body, wrap=tk.WORD, relief=tk.FLAT, padx=12, pady=8,
                            bg="#ffffff", cursor="arrow", state=tk.DISABLED, spacing1=1)
        sb = ttk.Scrollbar(body, orient=tk.VERTICAL, command=self.text.yview)
        self.text.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        md_render.configure_tags(self.text, base_size=10)
        t = self.text
        t.tag_configure("who_user", font=(UI_FONT, 9, "bold"), foreground="#1a7f37", spacing1=10)
        t.tag_configure("who_ai", font=(UI_FONT, 9, "bold"), foreground="#0b57d0", spacing1=10)
        t.tag_configure("meta", font=(UI_FONT, 8), foreground="#8c959f")
        t.tag_configure("user_body", background="#f0f7ff", lmargin1=8, lmargin2=8, rmargin=8)
        t.tag_configure("err", foreground="#cf222e", font=(UI_FONT, 9))
        t.tag_configure("think_toggle", foreground="#8250df", font=(UI_FONT, 9, "underline"))
        t.tag_configure("hint", foreground="#8c959f", font=(UI_FONT, 9), justify=tk.CENTER)
        t.tag_bind("think_toggle", "<Enter>", lambda e: t.configure(cursor="hand2"))
        t.tag_bind("think_toggle", "<Leave>", lambda e: t.configure(cursor="arrow"))

        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="复制", command=lambda: self.text.event_generate("<<Copy>>"))
        menu.add_command(label="全选", command=lambda: self.text.tag_add("sel", "1.0", "end"))
        self.text.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))
        self.text.bind("<Control-a>", lambda e: (self.text.tag_add("sel", "1.0", "end"), "break")[1])

    # -------------------------------------------------------------- models
    def refresh_models(self):
        models = ai_tutor.get_models()
        active = ai_tutor.get_active_model_id()
        self._model_map = {}
        opts = []
        for m in models:
            label = "%s · %s" % (m.get("name", "未命名"), m.get("model", ""))
            if label in self._model_map:
                label += " (%s)" % m["id"][-4:]
            self._model_map[label] = m["id"]
            opts.append(label)
        self.model_combo.configure(values=opts)
        current = self._model_map.get(self.model_var.get())
        if current is None:
            pick = next((o for o in opts if self._model_map[o] == active), opts[0] if opts else "")
            self.model_var.set(pick)

    def _model_id(self):
        return self._model_map.get(self.model_var.get())

    # ------------------------------------------------------------- render
    def _write(self, fn):
        self.text.configure(state=tk.NORMAL)
        try:
            fn()
        finally:
            self.text.configure(state=tk.DISABLED)

    def _at_bottom(self):
        return self.text.yview()[1] >= 0.995

    def _code_actions(self):
        acts = [("复制", self._copy_code)]
        if self.insert_code:
            acts.append(("插入编辑器", lambda code, lang: self.insert_code(code)))
        return acts

    def _copy_code(self, code, lang=None):
        self.clipboard_clear()
        self.clipboard_append(code)
        self._set_status("📋 代码已复制到剪贴板")

    def _render_msg(self, msg, streaming=False):
        t = self.text
        if msg["role"] == "user":
            t.insert("end", "🧑 你\n", ("who_user",))
            md_render.render(t, msg["content"], extra_tags=("user_body",))
            return
        model = (msg.get("info") or {}).get("model") or ""
        t.insert("end", "🤖 AI 老师", ("who_ai",))
        if model:
            t.insert("end", "  " + model, ("meta",))
        t.insert("end", "\n")
        reasoning = msg.get("reasoning") or ""
        if reasoning:
            if streaming and not msg.get("content"):
                t.insert("end", "💭 正在思考…\n", ("think_toggle",))
                tail = reasoning[-1500:]
                t.insert("end", ("…" if len(reasoning) > 1500 else "") + tail + "\n", ("md_think",))
            else:
                tag = "think_%d" % id(msg)
                label = "💭 已深度思考 %d 字（点击%s）\n" % (
                    len(reasoning), "收起" if msg.get("show_reasoning") else "展开")
                t.insert("end", label, ("think_toggle", tag))
                t.tag_bind(tag, "<Button-1>", lambda e, m=msg: self._toggle_reasoning(m))
                if msg.get("show_reasoning"):
                    t.insert("end", reasoning.strip() + "\n\n", ("md_think",))
        content = msg.get("content") or ""
        if content:
            md_render.render(t, content, code_actions=self._code_actions(), streaming=streaming)
        if streaming:
            t.insert("end", "▍", ("md_cursor",))
        if msg.get("error"):
            t.insert("end", "❌ " + msg["error"] + "\n", ("err",))
            if self.open_settings and ("Key" in msg["error"] or "设置" in msg["error"]):
                lnk = tk.Label(t, text="打开 AI 设置", fg="#0b57d0", bg="#ffffff",
                               cursor="hand2", font=(UI_FONT, 9, "underline"))
                lnk.bind("<Button-1>", lambda e: self.open_settings())
                t.window_create("end", window=lnk)
                t.insert("end", "\n")
        if msg.get("stopped"):
            t.insert("end", "⏹ 已停止生成\n", ("meta",))

    def _toggle_reasoning(self, msg):
        msg["show_reasoning"] = not msg.get("show_reasoning")
        if self._current is None:
            self._rerender_all(keep_view=True)

    def _rerender_all(self, keep_view=False):
        view = self.text.yview()[0]

        def do():
            self.text.delete("1.0", "end")
            if not self.messages:
                self.text.insert("end", "\n\n有任何编程问题都可以问我～\n\n"
                                        "我能看到你正在学的课程和编辑器里的代码，\n"
                                        "也可以点下方的快捷按钮快速提问。\n", ("hint",))
            for m in self.messages:
                if m is self._current:
                    self.text.mark_set("cur_start", "end-1c")
                    self.text.mark_gravity("cur_start", tk.LEFT)
                    self._render_msg(m, streaming=True)
                else:
                    self._render_msg(m)
        self._write(do)
        if keep_view:
            self.text.yview_moveto(view)
        else:
            self.text.see("end")

    def _render_current(self):
        if self._current is None:
            return
        follow = self._at_bottom()

        def do():
            self.text.delete("cur_start", "end-1c")
            self._render_msg(self._current, streaming=self.handle is not None)
        self._write(do)
        if follow:
            self.text.see("end")
        self._last_render = time.time()
        self._dirty = False

    # ------------------------------------------------------------ history
    def _load_history(self):
        self.messages = [{"role": h["role"], "content": h["content"]} for h in ai_tutor.load_history()]
        self._rerender_all()

    def clear(self):
        self.stop()
        ai_tutor.clear_history()
        self.messages = []
        self._rerender_all()
        self._set_status("对话已清空")

    # --------------------------------------------------------------- send
    def _on_enter(self, event):
        if event.state & 0x0001:  # Shift
            return None
        self.send()
        return "break"

    def _send_or_stop(self):
        if self.handle is not None:
            self.stop()
        else:
            self.send()

    def send(self):
        q = self.input.get("1.0", "end").strip()
        if not q:
            return
        if self.ask(q):
            self.input.delete("1.0", "end")

    def ask(self, question):
        """发送一个问题（也供外部调用，例如“AI 帮我”）。返回是否已发送。"""
        question = (question or "").strip()
        if not question:
            return False
        if self.handle is not None:
            self._set_status("⚠ 正在生成中，请先停止或等待完成")
            return False
        mid = self._model_id()
        model = ai_tutor.get_model(mid) if mid else ai_tutor.get_active_model()
        self.messages.append({"role": "user", "content": question})
        ai_msg = {"role": "assistant", "content": "", "reasoning": "", "info": {"model": (model or {}).get("model")}}
        self.messages.append(ai_msg)
        self._current = ai_msg
        self._question = question

        if not ai_tutor.model_ready(model):
            ai_msg["error"] = "当前模型还没有配置 API Key，请先在 AI 设置中填写"
            self._finish()
            return True

        context = None
        if self.ctx_var.get() and self.get_context:
            try:
                context = self.get_context() or None
            except Exception:
                context = None

        q = self.queue
        self.handle = ai_tutor.ask_ai_stream(
            question, context=context, model_id=mid, save=True,
            on_start=lambda: q.put(("start", None)),
            on_token=lambda s: q.put(("content", s)),
            on_reasoning=lambda s: q.put(("reasoning", s)),
            on_done=lambda full, info: q.put(("done", info)),
            on_error=lambda m: q.put(("error", m)),
        )
        self._t0 = time.time()
        self.send_btn.configure(text="■ 停止")
        self.regen_btn.configure(state=tk.DISABLED)
        self._set_status("⏳ 正在连接 AI…")
        self._rerender_all()
        self.after(self.POLL_MS, self._poll)
        return True

    def _poll(self):
        handle = self.handle
        if handle is None:
            return
        msg = self._current
        finished = False
        try:
            while True:
                kind, data = self.queue.get_nowait()
                if kind == "start":
                    self._set_status("✍ AI 正在思考…")
                elif kind == "content":
                    msg["content"] += data
                    self._dirty = True
                elif kind == "reasoning":
                    msg["reasoning"] += data
                    self._dirty = True
                elif kind == "done":
                    msg["info"].update(data or {})
                    finished = True
                elif kind == "error":
                    msg["error"] = data
                    finished = True
        except queue.Empty:
            pass

        if finished:
            self._finish()
            return
        if self._dirty:
            # 内容越长，重绘间隔越大，保证流畅
            interval = 0.04 + len(msg["content"]) / 40000.0
            if time.time() - self._last_render >= interval:
                self._render_current()
                n = len(msg["content"])
                speed = n / max(0.1, time.time() - self._t0)
                if n:
                    self._set_status("✍ 正在生成… %d 字 · %.0f 字/秒" % (n, speed))
                else:
                    self._set_status("💭 正在深度思考… %d 字" % len(msg["reasoning"]))
        self.after(self.POLL_MS, self._poll)

    def _finish(self, stopped=False):
        msg = self._current
        self.handle = None
        if msg is not None:
            if stopped:
                msg["stopped"] = True
            info = msg.get("info") or {}
            if msg.get("error"):
                self._set_status("❌ 请求失败")
            elif stopped:
                self._set_status("⏹ 已停止")
            else:
                parts = ["✅ 完成", "%.1f 秒" % info.get("elapsed", time.time() - self._t0)]
                usage = info.get("usage") or {}
                if usage.get("total_tokens"):
                    parts.append("%s tokens" % usage["total_tokens"])
                if info.get("finish_reason") == "length":
                    parts.append("⚠ 达到最大长度被截断，可在设置中调大“最大Token”")
                self._set_status(" · ".join(parts))
        self._current = None
        # 清空队列中残留事件
        try:
            while True:
                self.queue.get_nowait()
        except queue.Empty:
            pass
        self.send_btn.configure(text="发送 ➤")
        self.regen_btn.configure(state=tk.NORMAL)
        self._rerender_all()

    def stop(self):
        h = self.handle
        if h is None:
            return
        h.cancel()
        # 把已经收到的部分并入并保存，保证历史连续
        try:
            while True:
                kind, data = self.queue.get_nowait()
                if kind == "content" and self._current is not None:
                    self._current["content"] += data
        except queue.Empty:
            pass
        if self._current is not None and self._current.get("content") and self._question:
            ai_tutor.append_history(self._question, self._current["content"])
        self._finish(stopped=True)

    def regenerate(self):
        if self.handle is not None:
            return
        # 找到最后一个用户问题
        idx = None
        for i in range(len(self.messages) - 1, -1, -1):
            if self.messages[i]["role"] == "user":
                idx = i
                break
        if idx is None:
            self._set_status("还没有可以重新生成的问题")
            return
        question = self.messages[idx]["content"]
        had_answer = idx + 1 < len(self.messages) and self.messages[idx + 1].get("content")
        del self.messages[idx:]
        if had_answer:
            ai_tutor.pop_last_exchange()
        self.ask(question)

    def _set_status(self, s):
        self.status.configure(text=s)

    def focus_input(self):
        self.input.focus_set()

    def destroy(self):
        if self.handle is not None:
            self.handle.cancel()
            self.handle = None
        super().destroy()
