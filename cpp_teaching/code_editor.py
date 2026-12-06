# -*- coding: utf-8 -*-
"""轻量代码编辑器：行号、语法高亮、自动缩进、Tab 转空格、Ctrl+/ 注释。"""

import re
import tkinter as tk

CODE_FONT = ("Consolas", 11)

THEME = {
    "bg": "#1e1e1e", "fg": "#d4d4d4", "gutter_bg": "#252526", "gutter_fg": "#858585",
    "keyword": "#569cd6", "string": "#ce9178", "comment": "#6a9955", "number": "#b5cea8",
    "func": "#dcdcaa", "type": "#4ec9b0", "tag": "#569cd6", "attr": "#9cdcfe",
    "cursor": "#ffffff", "select": "#264f78", "curline": "#2a2d2e",
}

KEYWORDS = {
    "python": "False None True and as assert async await break class continue def del elif else except "
              "finally for from global if import in is lambda nonlocal not or pass raise return try while "
              "with yield print input len range int float str list dict set tuple self",
    "cpp": "auto bool break case catch char class const constexpr continue default delete do double else enum "
           "explicit false float for friend if inline int long namespace new nullptr operator private "
           "protected public return short signed sizeof static struct switch template this throw true try "
           "typedef typename unsigned using virtual void while include std cout cin endl string vector map set",
    "csharp": "abstract as async await base bool break case catch char class const continue decimal default "
              "do double else enum false finally float for foreach if in int interface internal is long "
              "namespace new null object override private protected public readonly return sealed static "
              "string struct switch this throw true try using var virtual void while Console",
    "java": "abstract boolean break byte case catch char class continue default do double else enum extends "
            "final finally float for if implements import instanceof int interface long new null package "
            "private protected public return short static super switch this throw throws true false try "
            "void while String System",
    "js": "async await break case catch class const continue default delete do else export extends false "
          "finally for function if import in instanceof let new null of return switch this throw true try "
          "typeof undefined var void while console",
    "go": "break case chan const continue default defer else fallthrough for func go goto if import "
          "interface map package range return select struct switch type var true false nil fmt "
          "int string bool float64 error",
    "php": "abstract and array as break case catch class const continue default do echo else elseif "
           "extends false final for foreach function if implements interface namespace new null "
           "private protected public return static switch this throw true try use while",
    "css": "",
    "html": "",
}

_COMMENT = {"python": "#", "php": "//", "html": None, "css": None}


def _patterns(lang):
    p = []
    if lang in ("html",):
        p.append(("comment", r"<!--[\s\S]*?-->"))
        p.append(("tag", r"</?[A-Za-z][\w-]*|/?>"))
        p.append(("attr", r"\b[\w-]+(?==)"))
        p.append(("string", r"\"[^\"\n]*\"|'[^'\n]*'"))
        p.append(("type", r"<!DOCTYPE[^>]*>"))
        return p
    if lang == "css":
        p.append(("comment", r"/\*[\s\S]*?\*/"))
        p.append(("tag", r"^[^{}\n]+(?=\{)"))
        p.append(("attr", r"[\w-]+(?=\s*:)"))
        p.append(("string", r"\"[^\"\n]*\"|'[^'\n]*'"))
        p.append(("number", r"#[0-9a-fA-F]{3,8}\b|\b\d+(\.\d+)?(px|rem|em|%|vh|vw|s|ms)?\b"))
        return p
    if lang == "python":
        p.append(("comment", r"#[^\n]*"))
        p.append(("string", r"(?:[rbfuRBFU]{0,2})(\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|\"[^\"\n]*\"|'[^'\n]*')"))
    else:
        p.append(("comment", r"//[^\n]*|/\*[\s\S]*?\*/" + (r"|#[^\n]*" if lang == "php" else "")))
        p.append(("string", r"`[^`]*`|\"(\\.|[^\"\\\n])*\"|'(\\.|[^'\\\n])*'"))
        if lang == "cpp":
            p.append(("type", r"#\s*\w+"))
    words = KEYWORDS.get(lang, "").split()
    if words:
        p.append(("keyword", r"\b(" + "|".join(map(re.escape, words)) + r")\b"))
    p.append(("number", r"\b\d+(\.\d+)?\b"))
    p.append(("func", r"\b[A-Za-z_]\w*(?=\s*\()"))
    return p


def comment_prefix(lang):
    if lang in ("python",):
        return "#"
    if lang in ("html",):
        return "<!--"
    if lang in ("css",):
        return "/*"
    return "//"


class CodeEditor(tk.Frame):
    def __init__(self, master, lang="python", height=12, readonly=False, on_run=None,
                 font=CODE_FONT, **kw):
        super().__init__(master, bg=THEME["bg"], **kw)
        self.lang = lang
        self.readonly = readonly
        self.on_run = on_run
        self._hl_job = None

        self.gutter = tk.Text(self, width=4, height=1, padx=6, takefocus=0, bd=0, relief=tk.FLAT,
                              bg=THEME["gutter_bg"], fg=THEME["gutter_fg"], font=font,
                              state=tk.DISABLED, cursor="arrow", highlightthickness=0)
        self.text = tk.Text(self, height=height, wrap=tk.NONE, undo=True, maxundo=200,
                            bg=THEME["bg"], fg=THEME["fg"], insertbackground=THEME["cursor"],
                            selectbackground=THEME["select"], font=font, bd=0, relief=tk.FLAT,
                            padx=8, pady=6, highlightthickness=0, tabs=("1c",))
        self.gutter.configure(pady=6)
        self.vbar = tk.Scrollbar(self, orient=tk.VERTICAL, command=self._yview)
        self.hbar = tk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.text.xview)
        self.text.configure(yscrollcommand=self._on_yscroll, xscrollcommand=self.hbar.set)

        self.gutter.grid(row=0, column=0, sticky="ns")
        self.text.grid(row=0, column=1, sticky="nsew")
        self.vbar.grid(row=0, column=2, sticky="ns")
        self.hbar.grid(row=1, column=1, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        for name in ("keyword", "string", "comment", "number", "func", "type", "tag", "attr"):
            self.text.tag_configure(name, foreground=THEME[name])
        self.text.tag_configure("curline", background=THEME["curline"])
        self.text.tag_lower("curline")
        self.text.tag_raise("sel")

        t = self.text
        t.bind("<<Modified>>", self._on_modified)
        t.bind("<KeyRelease>", lambda e: self._mark_curline())
        t.bind("<ButtonRelease-1>", lambda e: self._mark_curline())
        t.bind("<Configure>", lambda e: self._update_gutter())
        self.gutter.bind("<MouseWheel>", lambda e: (t.event_generate("<MouseWheel>", delta=e.delta), "break")[1])
        if readonly:
            t.bind("<Key>", self._readonly_key)
        else:
            t.bind("<Tab>", self._on_tab)
            t.bind("<Shift-Tab>", self._on_shift_tab)
            t.bind("<ISO_Left_Tab>", self._on_shift_tab)
            t.bind("<Return>", self._on_return)
            t.bind("<BackSpace>", self._on_backspace)
            t.bind("<Control-slash>", self._toggle_comment)
            t.bind("<Control-Return>", self._run)
            t.bind("<F5>", self._run)
            for o, c in (("(", ")"), ("[", "]"), ("{", "}"), ('"', '"'), ("'", "'")):
                t.bind(o, lambda e, o=o, c=c: self._autopair(o, c))
            for c in (")", "]", "}"):
                t.bind(c, lambda e, c=c: self._skip_close(c))

    # ---------------- API ----------------
    def get(self):
        return self.text.get("1.0", "end-1c")

    def set(self, code):
        ro = self.readonly
        self.text.configure(state=tk.NORMAL)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", code or "")
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.highlight()
        self._update_gutter()
        if ro:
            self.text.mark_set("insert", "1.0")
        lines = int(self.text.index("end-1c").split(".")[0])
        return lines

    def set_lang(self, lang):
        self.lang = lang
        self.highlight()

    def fit_height(self, min_lines=3, max_lines=22):
        lines = int(self.text.index("end-1c").split(".")[0])
        self.text.configure(height=max(min_lines, min(max_lines, lines)))

    def focus(self):
        self.text.focus_set()

    def insert_at_cursor(self, s):
        self.text.insert("insert", s)
        self.highlight()

    # ---------------- 显示 ----------------
    def _yview(self, *args):
        self.text.yview(*args)
        self.gutter.yview(*args)

    def _on_yscroll(self, first, last):
        self.vbar.set(first, last)
        self.gutter.yview_moveto(first)

    def _update_gutter(self):
        lines = int(self.text.index("end-1c").split(".")[0])
        content = "\n".join(str(i) for i in range(1, lines + 1))
        self.gutter.configure(state=tk.NORMAL, width=max(3, len(str(lines))) + 1)
        self.gutter.delete("1.0", "end")
        self.gutter.insert("1.0", content)
        self.gutter.configure(state=tk.DISABLED)
        self.gutter.yview_moveto(self.text.yview()[0])

    def _mark_curline(self):
        if self.readonly:
            return
        self.text.tag_remove("curline", "1.0", "end")
        self.text.tag_add("curline", "insert linestart", "insert lineend+1c")

    def _on_modified(self, event=None):
        if not self.text.edit_modified():
            return
        self.text.edit_modified(False)
        self._update_gutter()
        if self._hl_job:
            self.after_cancel(self._hl_job)
        self._hl_job = self.after(120, self.highlight)

    def highlight(self):
        self._hl_job = None
        t = self.text
        code = t.get("1.0", "end-1c")
        for name in ("keyword", "string", "comment", "number", "func", "type", "tag", "attr"):
            t.tag_remove(name, "1.0", "end")
        if len(code) > 60000:
            return
        taken = []  # 已着色区间（注释、字符串优先，避免内部关键字被再次着色）

        def free(a, b):
            return all(b <= x or a >= y for x, y in taken)

        for name, pat in _patterns(self.lang):
            flags = re.M
            for m in re.finditer(pat, code, flags):
                a, b = m.start(), m.end()
                if a == b or not free(a, b):
                    continue
                if name in ("comment", "string"):
                    taken.append((a, b))
                t.tag_add(name, "1.0+%dc" % a, "1.0+%dc" % b)

    # ---------------- 编辑行为 ----------------
    def _readonly_key(self, e):
        if (e.state & 0x4) and e.keysym.lower() in ("c", "a"):
            if e.keysym.lower() == "a":
                self.text.tag_add("sel", "1.0", "end")
                return "break"
            return None
        if e.keysym in ("Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next"):
            return None
        return "break"

    def _run(self, e=None):
        if self.on_run:
            self.on_run()
        return "break"

    def _on_tab(self, e):
        t = self.text
        if t.tag_ranges("sel"):
            first = int(t.index("sel.first").split(".")[0])
            last = int(t.index("sel.last").split(".")[0])
            for ln in range(first, last + 1):
                t.insert("%d.0" % ln, "    ")
        else:
            t.insert("insert", "    ")
        return "break"

    def _on_shift_tab(self, e):
        t = self.text
        if t.tag_ranges("sel"):
            first = int(t.index("sel.first").split(".")[0])
            last = int(t.index("sel.last").split(".")[0])
        else:
            first = last = int(t.index("insert").split(".")[0])
        for ln in range(first, last + 1):
            line = t.get("%d.0" % ln, "%d.end" % ln)
            n = len(line) - len(line.lstrip(" "))
            if n:
                t.delete("%d.0" % ln, "%d.%d" % (ln, min(4, n)))
        return "break"

    def _on_return(self, e):
        t = self.text
        line = t.get("insert linestart", "insert")
        indent = re.match(r"[ \t]*", line).group(0)
        stripped = line.rstrip()
        after = t.get("insert", "insert lineend").strip()
        if stripped.endswith((":", "{", "(", "[")):
            if stripped.endswith("{") and after.startswith("}"):
                t.insert("insert", "\n" + indent + "    " + "\n" + indent)
                t.mark_set("insert", "insert -1l lineend")
            else:
                t.insert("insert", "\n" + indent + "    ")
        else:
            t.insert("insert", "\n" + indent)
        t.see("insert")
        return "break"

    def _on_backspace(self, e):
        t = self.text
        if t.tag_ranges("sel"):
            return None
        before = t.get("insert linestart", "insert")
        if before and before.strip() == "" and len(before) >= 4 and len(before) % 4 == 0:
            t.delete("insert-4c", "insert")
            return "break"
        pair = t.get("insert-1c", "insert+1c")
        if pair in ("()", "[]", "{}", '""', "''"):
            t.delete("insert-1c", "insert+1c")
            return "break"
        return None

    def _autopair(self, o, c):
        t = self.text
        if t.tag_ranges("sel"):
            sel = t.get("sel.first", "sel.last")
            t.delete("sel.first", "sel.last")
            t.insert("insert", o + sel + c)
            return "break"
        nxt = t.get("insert", "insert+1c")
        if o == c and nxt == c:  # 引号：跳过已有的闭合引号
            t.mark_set("insert", "insert+1c")
            return "break"
        if nxt and (nxt.isalnum() or nxt == "_"):
            return None
        prev = t.get("insert-1c", "insert")
        if o == c and prev and (prev.isalnum() or prev == "\\"):
            return None
        t.insert("insert", o + c)
        t.mark_set("insert", "insert-1c")
        return "break"

    def _skip_close(self, c):
        t = self.text
        if t.get("insert", "insert+1c") == c:
            t.mark_set("insert", "insert+1c")
            return "break"
        return None

    def _toggle_comment(self, e=None):
        t = self.text
        prefix = comment_prefix(self.lang)
        suffix = {"<!--": " -->", "/*": " */"}.get(prefix, "")
        if t.tag_ranges("sel"):
            first = int(t.index("sel.first").split(".")[0])
            last = int(t.index("sel.last").split(".")[0])
        else:
            first = last = int(t.index("insert").split(".")[0])
        lines = [t.get("%d.0" % i, "%d.end" % i) for i in range(first, last + 1)]
        all_commented = all(l.strip().startswith(prefix) for l in lines if l.strip())
        for i, line in zip(range(first, last + 1), lines):
            if not line.strip():
                continue
            if all_commented:
                new = re.sub(r"^(\s*)" + re.escape(prefix) + " ?", r"\1", line, count=1)
                if suffix and new.rstrip().endswith(suffix.strip()):
                    new = new.rstrip()[: -len(suffix.strip())].rstrip()
            else:
                ind = re.match(r"\s*", line).group(0)
                new = ind + prefix + " " + line[len(ind):] + suffix
            t.delete("%d.0" % i, "%d.end" % i)
            t.insert("%d.0" % i, new)
        return "break"
