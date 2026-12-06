# -*- coding: utf-8 -*-
"""语言注册表：统一管理所有编程语言的元数据与课程数据加载。

run_mode 决定“运行检查”的工作方式：
  inline  - 内置 Python 解释器直接执行
  node    - 调用 Node.js 执行 JavaScript
  java    - 调用 javac/java 编译执行
  paste   - 用户用本地编译器/解释器运行后，把输出粘贴回来比对
  markup  - HTML/CSS 无标准输出，改为检查代码是否包含必需元素
"""

import importlib


def _spec(lang_id, name, short, modules, run_mode, hint=""):
    return {
        "id": lang_id,
        "name": name,
        "short": short,
        "modules": modules,
        "run_mode": run_mode,
        "hint": hint,
    }


# 模块三元组：(模块名, 课程列表变量名, 阶段列表变量名)
LANGUAGE_SPECS = [
    _spec("cpp", "C++", "C++", [
        ("lessons_cpp", "lessons_cpp", "PHASES_CPP"),
        ("lessons_cpp_advanced", "lessons_cpp_advanced", "PHASES_CPP_ADVANCED"),
        ("lessons_cpp_v3", "lessons_cpp_v3", "PHASES_CPP_V3"),
    ], "paste", "g++ -std=c++17 -o main main.cpp"),

    _spec("python", "Python", "Python", [
        ("lessons_python", "lessons_python", "PHASES_PYTHON"),
        ("lessons_python_advanced", "lessons_python_advanced", "PHASES_PYTHON_ADVANCED"),
        ("lessons_python_v3", "lessons_python_v3", "PHASES_PYTHON_V3"),
    ], "inline"),

    _spec("csharp", "C#", "C#", [
        ("lessons_csharp", "lessons_csharp", "PHASES_CSHARP"),
        ("lessons_csharp_advanced", "lessons_csharp_advanced", "PHASES_CSHARP_ADVANCED"),
        ("lessons_csharp_v3", "lessons_csharp_v3", "PHASES_CSHARP_V3"),
    ], "paste", "dotnet run"),

    _spec("java", "Java", "Java", [
        ("lessons_java", "lessons_java", "PHASES_JAVA"),
        ("lessons_java_advanced", "lessons_java_advanced", "PHASES_JAVA_ADVANCED"),
        ("lessons_java_v3", "lessons_java_v3", "PHASES_JAVA_V3"),
    ], "java", "javac Main.java && java Main"),

    _spec("js", "JavaScript", "JS", [
        ("lessons_js", "lessons_js", "PHASES_JS"),
        ("lessons_js_advanced", "lessons_js_advanced", "PHASES_JS_ADVANCED"),
        ("lessons_js_v3", "lessons_js_v3", "PHASES_JS_V3"),
    ], "node", "node main.js"),

    _spec("go", "Go", "Go", [
        ("lessons_go", "lessons_go", "PHASES_GO"),
        ("lessons_go_advanced", "lessons_go_advanced", "PHASES_GO_ADVANCED"),
        ("lessons_go_v3", "lessons_go_v3", "PHASES_GO_V3"),
    ], "paste", "go run main.go"),

    _spec("php", "PHP", "PHP", [
        ("lessons_php", "lessons_php", "PHASES_PHP"),
        ("lessons_php_advanced", "lessons_php_advanced", "PHASES_PHP_ADVANCED"),
        ("lessons_php_v3", "lessons_php_v3", "PHASES_PHP_V3"),
    ], "paste", "php main.php"),

    _spec("html", "HTML", "HTML", [
        ("lessons_html", "lessons_html", "PHASES_HTML"),
        ("lessons_html_advanced", "lessons_html_advanced", "PHASES_HTML_ADVANCED"),
    ], "markup"),

    _spec("css", "CSS", "CSS", [
        ("lessons_css", "lessons_css", "PHASES_CSS"),
        ("lessons_css_advanced", "lessons_css_advanced", "PHASES_CSS_ADVANCED"),
    ], "markup"),
]

_BY_ID = {s["id"]: s for s in LANGUAGE_SPECS}

# 加载失败的模块（用于诊断）
LOAD_ERRORS = {}

# 每种语言的“易错提醒”，在课程页统一展示（不再重复粘贴到每一步的讲解里）
TIPS = {
    "cpp": [
        "每条语句以分号 ; 结尾；花括号 { } 必须成对",
        "使用 cout / cin 需要 #include <iostream>，并 using namespace std;",
        "整数相除会截断小数：5 / 2 == 2，需要小数时写 5 / 2.0 或 (double)a / b",
        "把小数赋给 int 会直接舍去小数部分：int a = 5.9; 得到 5",
        "输出不匹配时，先检查空格、换行（endl / \\n）与题目要求是否一致",
    ],
    "python": [
        "缩进必须一致，推荐 4 个空格，不要混用 Tab 与空格",
        "if / for / def 等语句末尾要有冒号 :，下一行要缩进",
        "input() 得到的是字符串，做数学运算前用 int() / float() 转换",
        "一行读多个数：a, b = map(int, input().split())",
        "print 多个值默认用空格分隔，可用 sep= 和 end= 控制",
    ],
    "csharp": [
        "语句以分号结尾，类名与文件名建议一致，程序入口是 static void Main",
        "Console.ReadLine() 返回 string，用 int.Parse() 转为数字",
        "字符串插值写法：$\"姓名：{name}\"",
        "C# 区分大小写：Console 不能写成 console",
    ],
    "java": [
        "public class 的类名必须与文件名一致（本程序默认按类名保存）",
        "程序入口是 public static void main(String[] args)",
        "读取输入用 Scanner sc = new Scanner(System.in);",
        "整数相除会截断小数；比较字符串内容要用 equals() 而不是 ==",
    ],
    "js": [
        "优先使用 const / let，避免使用 var",
        "比较时用 === 而不是 ==，避免隐式类型转换",
        "console.log 输出数组/对象时格式为 [ 1, 2 ]，与 JSON.stringify 不同",
        "异步代码（Promise / setTimeout）的输出顺序与书写顺序可能不同",
    ],
    "go": [
        "每个可执行程序都需要 package main 和 func main()",
        "导入了但没有使用的包、声明了但没使用的变量都会导致编译错误",
        ":= 只能在函数内部使用；左花括号 { 不能换行写",
        "fmt.Println 会在多个参数之间自动加空格",
    ],
    "php": [
        "代码写在 <?php 之后；变量以 $ 开头，语句以分号结尾",
        "字符串拼接用点号 .，双引号中的变量会被解析，单引号不会",
        "echo 不会自动换行，需要时输出 \"\\n\" 或 PHP_EOL",
    ],
    "html": [
        "大多数标签需要成对出现：<p>…</p>；<img>、<br>、<hr> 等是空元素",
        "属性值用双引号包裹：<a href=\"…\">",
        "页面第一行写 <!DOCTYPE html>，并在 <head> 中声明 <meta charset=\"UTF-8\">",
    ],
    "css": [
        "每条声明以分号结尾：color: red;",
        "类选择器用 . 开头，id 选择器用 # 开头",
        "样式不生效时，检查选择器是否写对、是否被更高优先级的规则覆盖",
    ],
}

_COURSE_CACHE = {}


def all_specs():
    return list(LANGUAGE_SPECS)


def get_spec(lang_id):
    return _BY_ID.get(lang_id)


def language_ids():
    return [s["id"] for s in LANGUAGE_SPECS]


def get_tips(lang_id):
    return TIPS.get(lang_id, [])


def effective_mode(lang_id):
    """实际运行方式：inline / markup / run（本机有工具链）/ paste（需粘贴输出）。"""
    spec = get_spec(lang_id) or {}
    mode = spec.get("run_mode", "paste")
    if mode in ("inline", "markup"):
        return mode
    try:
        import checker
        if checker.runner_available(lang_id):
            return "run"
    except Exception:
        pass
    return "paste"


def load_course(lang_id):
    """加载某语言的 (lessons, phases)。模块缺失时返回空列表而非崩溃。"""
    if lang_id in _COURSE_CACHE:
        lessons, phases = _COURSE_CACHE[lang_id]
        return list(lessons), list(phases)
    spec = get_spec(lang_id)
    if not spec:
        return [], []
    lessons, phases = [], []
    for mod_name, list_attr, phases_attr in spec["modules"]:
        try:
            mod = importlib.import_module(mod_name)
            lessons.extend(getattr(mod, list_attr, []) or [])
            for p in (getattr(mod, phases_attr, []) or []):
                if p not in phases:
                    phases.append(p)
        except Exception as exc:  # noqa: BLE001
            LOAD_ERRORS[mod_name] = "%s: %s" % (type(exc).__name__, exc)
    for l in lessons:  # 兜底：确保课程所属阶段都在阶段列表中
        if l.get("phase") not in phases:
            phases.append(l.get("phase"))
    _COURSE_CACHE[lang_id] = (lessons, phases)
    return list(lessons), list(phases)


def available_languages():
    """只返回课程数据可成功加载的语言。"""
    return [s for s in LANGUAGE_SPECS if load_course(s["id"])[0]]
