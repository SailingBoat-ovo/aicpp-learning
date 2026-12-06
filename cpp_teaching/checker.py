# -*- coding: utf-8 -*-
"""代码运行与检查引擎。

运行方式（由 languages.effective_mode 决定）：
  * inline  -> Python：源码运行时用独立子进程（可超时终止、互不污染），
               打包运行时在后台线程内执行并带超时保护
  * run     -> 调用本机工具链编译/运行（Node.js、JDK、Go、g++、PHP）
  * paste   -> 本机没有对应工具链时，用户自行运行后粘贴输出比对
  * markup  -> HTML/CSS 结构检查

所有检查函数都返回 (passed: bool, message: str)，且可以安全地在后台线程调用。
"""

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

_TIMEOUT = 10        # 普通程序运行超时（秒）
_BUILD_TIMEOUT = 60  # 编译超时（go/g++ 首次编译较慢）

_NO_WINDOW = 0x08000000 if os.name == "nt" else 0  # Windows 下不弹出黑色控制台


# ---------------- 比对 ----------------

def normalize_output(text):
    lines = (text or "").replace("\r\n", "\n").strip().split("\n")
    return "\n".join(l.strip() for l in lines if l.strip())


def _build_diff(actual, expected):
    diff_lines = []
    a_lines = actual.split("\n")
    e_lines = expected.split("\n")
    for i in range(max(len(a_lines), len(e_lines))):
        a = a_lines[i] if i < len(a_lines) else "(缺少这一行)"
        if i >= len(e_lines):
            diff_lines.append("  第%d行: 多出了 '%s'" % (i + 1, a))
            continue
        e = e_lines[i]
        if a != e:
            hint = ""
            if a.replace(" ", "") == e.replace(" ", ""):
                hint = "  ← 只差空格"
            elif a.lower() == e.lower():
                hint = "  ← 只差大小写"
            diff_lines.append("  第%d行: 期望 '%s'，你的 '%s'%s" % (i + 1, e, a, hint))
        else:
            diff_lines.append("  第%d行: ✓ '%s'" % (i + 1, a))
    return diff_lines


def _compare(actual_raw, expected_raw, open_exercise=False):
    actual = normalize_output(actual_raw)
    expected = normalize_output(expected_raw)
    if open_exercise or not expected:
        if not actual:
            return True, "✅ 运行成功（本题为开放练习，没有标准输出）"
        return True, "✅ 运行成功！本题为开放练习，请自行确认输出是否符合预期：\n\n" + actual[:2000]
    if actual == expected:
        return True, "✅ 通过！输出完全正确！\n\n你的输出：\n" + actual[:1500]
    diff = _build_diff(actual, expected)
    shown = actual if actual else "（没有任何输出）"
    return False, ("❌ 输出不匹配\n\n你的输出:\n" + shown[:1500] +
                   "\n\n期望输出:\n" + expected +
                   "\n\n逐行对比:\n" + "\n".join(diff[:30]))


# ---------------- 子进程工具 ----------------

def _run_subprocess(cmd, cwd, stdin_text="", timeout=_TIMEOUT, env=None):
    try:
        proc = subprocess.run(
            cmd, cwd=cwd, input=stdin_text or "",
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace", env=env,
            creationflags=_NO_WINDOW,
        )
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    except subprocess.TimeoutExpired:
        return -1, "", "运行超时（超过 %d 秒），请检查是否有死循环或在等待输入" % timeout
    except FileNotFoundError:
        return -2, "", "__MISSING__"
    except Exception as e:  # noqa: BLE001
        return -3, "", "%s: %s" % (type(e).__name__, e)


def _utf8_env():
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def _clean_err(err, tmpdir):
    err = (err or "").strip()
    if tmpdir:
        err = err.replace(tmpdir + os.sep, "").replace(tmpdir, "")
    return err[-1500:]


# ---------------- Python ----------------

class _Timeout(BaseException):
    pass


# input("提示语") 的提示语写到 stderr，不计入输出比对——初学者写提示语也能通过
_LAUNCHER = """import builtins, runpy, sys
_orig_input = builtins.input
def _input(prompt=""):
    if prompt:
        sys.stderr.write(str(prompt))
    return _orig_input()
builtins.input = _input
runpy.run_path("main.py", run_name="__main__")
"""


def _quiet_input(prompt=""):
    line = sys.stdin.readline()
    if not line:
        raise EOFError("EOF when reading a line")
    return line.rstrip("\r\n")


def _python_inprocess(code, sample_input, timeout=_TIMEOUT):
    """打包环境：在后台线程执行学生代码，带超时与输入输出重定向。"""
    if re.search(r"^\s*(import|from)\s+multiprocessing", code, re.M):
        return 1, "", "打包版程序内无法运行多进程代码，请安装 Python 后在本地运行（python main.py）"
    out_io = io.StringIO()
    in_io = io.StringIO(sample_input or "")
    box = {}
    deadline = [time.time() + timeout]

    def tracer(frame, event, arg):
        if time.time() > deadline[0]:
            raise _Timeout()
        return tracer

    def target():
        old_in, old_out, old_err = sys.stdin, sys.stdout, sys.stderr
        sys.stdin, sys.stdout, sys.stderr = in_io, out_io, out_io
        sys.settrace(tracer)
        try:
            exec(compile(code, "main.py", "exec"),
                 {"__name__": "__main__", "__builtins__": __builtins__, "input": _quiet_input})
        except _Timeout:
            box["err"] = "运行超时（超过 %d 秒），请检查是否有死循环" % timeout
        except SystemExit:
            pass
        except BaseException as e:  # noqa: BLE001
            import traceback
            tb = traceback.extract_tb(e.__traceback__)
            line = next((f.lineno for f in reversed(tb) if f.filename == "main.py"), None)
            where = "第 %s 行: " % line if line else ""
            box["err"] = "%s%s: %s" % (where, type(e).__name__, e)
        finally:
            sys.settrace(None)
            sys.stdin, sys.stdout, sys.stderr = old_in, old_out, old_err

    t = threading.Thread(target=target, daemon=True)
    t.start()
    t.join(timeout + 2)
    if t.is_alive():
        return None, "", "运行超时（超过 %d 秒），程序可能卡在阻塞调用上" % timeout
    return (1 if "err" in box else 0), out_io.getvalue(), box.get("err", "")


def run_python(code, sample_input="", timeout=_TIMEOUT):
    """返回 (returncode, stdout, stderr)。"""
    try:
        compile(code, "main.py", "exec")
    except SyntaxError as e:
        return 1, "", "语法错误: 第%s行: %s\n%s" % (e.lineno, e.msg, (e.text or "").rstrip())
    frozen = getattr(sys, "frozen", False)
    if not frozen and sys.executable:
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "main.py"), "w", encoding="utf-8") as f:
                f.write(code)
            with open(os.path.join(d, "_launch.py"), "w", encoding="utf-8") as f:
                f.write(_LAUNCHER)
            rc, out, err = _run_subprocess([sys.executable, "-I", "-X", "utf8", "_launch.py"], d, sample_input,
                                           timeout, env=_utf8_env())
            if rc != -2:
                return rc, out, _simplify_py_traceback(_clean_err(err, d))
    rc, out, err = _python_inprocess(code, sample_input, timeout)
    return rc, out, err


def _simplify_py_traceback(err):
    """把冗长的 Traceback 精简为 “第 N 行: 错误类型: 信息”。"""
    if "Traceback" not in err:
        return err
    lines = err.strip().splitlines()
    last = lines[-1] if lines else err
    lineno = None
    for l in lines:
        m = re.search(r'File "main\.py", line (\d+)', l)
        if m:
            lineno = m.group(1)
    return ("第 %s 行: %s" % (lineno, last)) if lineno else last


def check_python(code, sample_input, expected_output, open_exercise=False):
    rc, out, err = run_python(code, sample_input)
    if rc != 0:
        msg = "❌ 运行出错\n\n" + err
        if out.strip():
            msg += "\n\n出错前的输出:\n" + out.strip()[:800]
        if "EOFError" in err:
            msg += "\n\n提示：input() 读不到数据——本题样例输入里没有这么多行。"
        return False, msg
    return _compare(out, expected_output, open_exercise)


# ---------------- 其他语言运行器 ----------------

def _which(*names):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    return None


def _java_class(code):
    m = re.search(r"public\s+(?:final\s+)?class\s+([A-Za-z_$][\w$]*)", code)
    return m.group(1) if m else "Main"


def _run_node(code, stdin, d):
    node = _which("node")
    p = os.path.join(d, "main.js")
    with open(p, "w", encoding="utf-8") as f:
        f.write(code)
    return _run_subprocess([node, p], d, stdin)


def _run_java(code, stdin, d):
    javac, java = _which("javac"), _which("java")
    cls = _java_class(code)
    p = os.path.join(d, cls + ".java")
    with open(p, "w", encoding="utf-8") as f:
        f.write(code)
    rc, out, err = _run_subprocess([javac, "-encoding", "UTF-8", p], d, timeout=_BUILD_TIMEOUT)
    if rc != 0:
        return rc, out, "编译错误:\n" + err
    return _run_subprocess([java, "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8",
                            "-cp", d, cls], d, stdin)


def _run_go(code, stdin, d):
    go = _which("go")
    p = os.path.join(d, "main.go")
    with open(p, "w", encoding="utf-8") as f:
        f.write(code)
    env = dict(os.environ)
    env.setdefault("GOFLAGS", "-mod=mod")
    rc, out, err = _run_subprocess([go, "build", "-o", os.path.join(d, "main.exe"), p], d,
                                   timeout=_BUILD_TIMEOUT, env=env)
    if rc != 0:
        return rc, out, "编译错误:\n" + err
    return _run_subprocess([os.path.join(d, "main.exe")], d, stdin)


def _run_cpp(code, stdin, d):
    cxx = _which("g++", "clang++")
    p = os.path.join(d, "main.cpp")
    with open(p, "w", encoding="utf-8") as f:
        f.write(code)
    exe = os.path.join(d, "main.exe")
    rc, out, err = _run_subprocess([cxx, "-std=c++17", "-O1", "-o", exe, p], d, timeout=_BUILD_TIMEOUT)
    if rc != 0:
        return rc, out, "编译错误:\n" + err
    return _run_subprocess([exe], d, stdin)


def _run_php(code, stdin, d):
    php = _which("php")
    p = os.path.join(d, "main.php")
    with open(p, "w", encoding="utf-8") as f:
        f.write(code)
    return _run_subprocess([php, p], d, stdin)


_CS_INIT = """using System.Runtime.CompilerServices;
static class __TutorInit
{
    [ModuleInitializer]
    internal static void Init()
    {
        System.Console.OutputEncoding = new System.Text.UTF8Encoding(false);
        System.Console.InputEncoding = new System.Text.UTF8Encoding(false);
    }
}
"""
_cs_lock = threading.Lock()


def _run_csharp(code, stdin, d):
    """C#：复用一个缓存的控制台工程（首次创建约需数秒），每次只替换 Program.cs。"""
    dotnet = _which("dotnet")
    from app_paths import data_file
    proj = data_file("csharp_runner")
    env = dict(os.environ)
    env.update(DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1", DOTNET_SKIP_FIRST_TIME_EXPERIENCE="1")
    with _cs_lock:
        if not any(f.endswith(".csproj") for f in (os.listdir(proj) if os.path.isdir(proj) else [])):
            rc, out, err = _run_subprocess([dotnet, "new", "console", "-o", proj, "-n", "Main", "--force"],
                                           d, timeout=120, env=env)
            if rc != 0:
                return rc, out, "创建 C# 工程失败:\n" + (err or out)
        with open(os.path.join(proj, "Program.cs"), "w", encoding="utf-8") as f:
            f.write(code)
        with open(os.path.join(proj, "_TutorInit.cs"), "w", encoding="utf-8") as f:
            f.write(_CS_INIT)
        # 删除上次的编译产物，强制重新编译：MSBuild 的增量判断偶尔会误判“已是最新”，导致运行旧程序
        import glob
        for old in glob.glob(os.path.join(proj, "obj", "*", "*", "Main.dll")) + \
                glob.glob(os.path.join(proj, "bin", "*", "*", "Main.dll")):
            try:
                os.remove(old)
            except OSError:
                pass
        rc, out, err = _run_subprocess([dotnet, "build", proj, "-nologo", "-v", "q", "-clp:NoSummary;ErrorsOnly"],
                                       proj, timeout=120, env=env)
        if rc != 0:
            lines = []
            for l in (out + err).splitlines():
                if "error" not in l.lower():
                    continue
                l = re.sub(r"\s*\[[^\]]*\.csproj\]\s*$", "", l)
                l = l.split("Program.cs")[-1]
                l = re.sub(r"^\((\d+),(\d+)\):\s*", r"第 \1 行第 \2 列: ", l)
                if l not in lines:
                    lines.append(l)
            msg = "\n".join(lines)
            return rc, "", "编译错误:\n" + (msg or out or err)
        return _run_subprocess([dotnet, "run", "--project", proj, "--no-build"], proj, stdin, env=env)


# lang_id -> (检测工具, 运行函数, 工具名称)
RUNNERS = {
    "csharp": (("dotnet",), _run_csharp, ".NET SDK"),
    "js": (("node",), _run_node, "Node.js"),
    "java": (("javac",), _run_java, "JDK"),
    "go": (("go",), _run_go, "Go"),
    "cpp": (("g++", "clang++"), _run_cpp, "g++"),
    "php": (("php",), _run_php, "PHP"),
}

_avail_cache = {}


def runner_available(lang_id):
    if lang_id not in RUNNERS:
        return False
    if lang_id not in _avail_cache:
        _avail_cache[lang_id] = _which(*RUNNERS[lang_id][0]) is not None
    return _avail_cache[lang_id]


def runner_name(lang_id):
    return RUNNERS[lang_id][2] if lang_id in RUNNERS else ""


def run_program(lang_id, code, sample_input=""):
    """用本机工具链运行，返回 (returncode, stdout, stderr)。"""
    if lang_id == "python":
        return run_python(code, sample_input)
    if not runner_available(lang_id):
        return -2, "", "未检测到 %s" % runner_name(lang_id)
    with tempfile.TemporaryDirectory() as d:
        rc, out, err = RUNNERS[lang_id][1](code, sample_input, d)
        return rc, out, _clean_err(err, d)


def check_with_runner(lang_id, code, sample_input, expected_output, open_exercise=False):
    rc, out, err = run_program(lang_id, code, sample_input)
    if rc == -2:
        return False, "未检测到 %s，请安装后重试，或用本地环境运行后把输出粘贴到下方" % runner_name(lang_id)
    if rc != 0:
        msg = "❌ " + (err.strip() or "程序异常退出 (exit %s)" % rc)
        if out.strip():
            msg += "\n\n已有输出:\n" + out.strip()[:800]
        return False, msg
    return _compare(out, expected_output, open_exercise)


# 兼容旧接口
def check_node(code, sample_input, expected_output):
    return check_with_runner("js", code, sample_input, expected_output)


def check_java(code, sample_input, expected_output):
    return check_with_runner("java", code, sample_input, expected_output)


# ---------------- 粘贴输出比对 ----------------

def check_pasted_output(user_output, expected_output, open_exercise=False):
    if not (user_output or "").strip():
        return False, "请先在本地运行代码，并将输出粘贴到下方“运行输出”框中"
    return _compare(user_output, expected_output, open_exercise)


check_cpp_output = check_pasted_output


# ---------------- HTML / CSS 结构检查 ----------------

def _strip_comments(code):
    code = re.sub(r"<!--.*?-->", "", code or "", flags=re.S)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    return code


def _norm_css(s):
    return re.sub(r"\s*:\s*", ": ", s)


def check_markup(code, sample_input, expected_output, required=()):
    body = _strip_comments(code)
    if not body.strip():
        return False, "请先编写代码"

    missing = []
    norm_body = _norm_css(body)
    for token in (required or ()):
        if token.startswith("<") and not token.startswith("<!"):
            tag = token.strip("<>").split()[0]
            if not re.search(r"<%s[\s>/]" % re.escape(tag), body, re.I):
                missing.append(token)
        elif token.lower() == "<!doctype html>":
            if not re.search(r"<!doctype\s+html\s*>", body, re.I):
                missing.append(token)
        elif ":" in token and not token.startswith((":", "@", ".", "#")):
            if _norm_css(token) not in norm_body:  # 容忍 "display:flex" / "display : flex"
                missing.append(token)
        elif token not in body:
            missing.append(token)

    if missing:
        return False, "❌ 还缺少以下内容：\n  - " + "\n  - ".join(missing)

    for tag in ("html", "head", "body", "div", "ul", "ol", "table", "form", "p",
                "header", "nav", "main", "article", "footer", "section", "style"):
        opens = len(re.findall(r"<%s[\s>]" % tag, body, re.I))
        closes = len(re.findall(r"</%s\s*>" % tag, body, re.I))
        if opens and opens != closes:
            return False, "❌ 标签 <%s> 没有正确闭合（开始 %d 个，结束 %d 个）" % (tag, opens, closes)

    if body.count("{") != body.count("}"):
        return False, "❌ CSS 的花括号 { } 不成对（{ %d 个，} %d 个）" % (body.count("{"), body.count("}"))

    return True, "✅ 通过！结构完整，要求的元素都在！"


# ---------------- 统一入口 ----------------

def check_code(lang_id, code, sample_input, expected_output, run_mode="paste", required=(),
               pasted_output="", open_exercise=False):
    """按运行模式分派检查逻辑。"""
    try:
        if run_mode == "inline":
            return check_python(code, sample_input, expected_output, open_exercise)
        if run_mode in ("run", "node", "java"):
            return check_with_runner(lang_id, code, sample_input, expected_output, open_exercise)
        if run_mode == "markup":
            return check_markup(code, sample_input, expected_output, required)
        return check_pasted_output(pasted_output or code, expected_output, open_exercise)
    except Exception as e:  # noqa: BLE001
        return False, "检查时出错: %s: %s" % (type(e).__name__, e)
