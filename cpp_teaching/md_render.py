# -*- coding: utf-8 -*-
"""把（流式到达的、可能不完整的）Markdown 渲染进 tk.Text。

支持：标题、粗体、斜体、行内代码、围栏代码块（带“复制 / 插入编辑器”按钮）、
无序/有序列表、引用、分隔线、表格（等宽显示）。未闭合的代码块按代码块显示，
因此流式输出时格式也能实时呈现。
"""

import re
import tkinter as tk

UI_FONT = "Microsoft YaHei UI"
CODE_FONT = "Consolas"

_INLINE_RE = re.compile(r"(`[^`\n]+`|\*\*[^*\n]+\*\*|__[^_\n]+__|(?<![\w*])\*[^*\n]+\*(?!\w))")


def configure_tags(text, base_size=10, dark=False):
    fg = "#e6e6e6" if dark else "#1f2328"
    muted = "#9aa0a6" if dark else "#6e7781"
    text.tag_configure("md_p", font=(UI_FONT, base_size), foreground=fg, spacing1=2, spacing3=2)
    text.tag_configure("md_b", font=(UI_FONT, base_size, "bold"))
    text.tag_configure("md_i", font=(UI_FONT, base_size, "italic"))
    text.tag_configure("md_h1", font=(UI_FONT, base_size + 5, "bold"), foreground="#0b57d0",
                       spacing1=8, spacing3=4)
    text.tag_configure("md_h2", font=(UI_FONT, base_size + 3, "bold"), foreground="#0b57d0",
                       spacing1=6, spacing3=3)
    text.tag_configure("md_h3", font=(UI_FONT, base_size + 1, "bold"), foreground="#174ea6",
                       spacing1=4, spacing3=2)
    text.tag_configure("md_code_inline", font=(CODE_FONT, base_size), background="#eff1f3",
                       foreground="#c7254e")
    text.tag_configure("md_code", font=(CODE_FONT, base_size), background="#f6f8fa",
                       foreground="#1f2328", lmargin1=14, lmargin2=14, rmargin=8,
                       spacing1=0, spacing3=0)
    text.tag_configure("md_code_head", font=(UI_FONT, base_size - 1), foreground=muted,
                       background="#eaeef2", lmargin1=14, spacing1=6)
    text.tag_configure("md_li", lmargin1=12, lmargin2=30)
    text.tag_configure("md_quote", foreground=muted, lmargin1=16, lmargin2=16,
                       font=(UI_FONT, base_size, "italic"))
    text.tag_configure("md_hr", foreground="#d0d7de")
    text.tag_configure("md_table", font=(CODE_FONT, base_size - 1), foreground=fg)
    text.tag_configure("md_think", font=(UI_FONT, base_size - 1), foreground="#8a8f98",
                       lmargin1=14, lmargin2=14)
    text.tag_configure("md_cursor", foreground="#0b57d0")
    text.tag_raise("md_code_inline")


def _insert_inline(text, line, base_tags):
    pos = 0
    for m in _INLINE_RE.finditer(line):
        if m.start() > pos:
            text.insert("end", line[pos:m.start()], base_tags)
        tok = m.group(0)
        if tok.startswith("`"):
            text.insert("end", tok[1:-1], base_tags + ("md_code_inline",))
        elif tok.startswith("**") or tok.startswith("__"):
            text.insert("end", tok[2:-2], base_tags + ("md_b",))
        else:
            text.insert("end", tok[1:-1], base_tags + ("md_i",))
        pos = m.end()
    if pos < len(line):
        text.insert("end", line[pos:], base_tags)


def render(text, md, extra_tags=(), code_actions=None, streaming=False):
    """在 text 末尾追加渲染后的 md。

    code_actions: [(label, callback(code, lang)), ...] 代码块右上角的按钮
    """
    base = ("md_p",) + tuple(extra_tags)
    lines = md.replace("\r\n", "\n").split("\n")
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        fence = re.match(r"^\s*(```|~~~)\s*([\w+#.-]*)", line)
        if fence:
            marker, lang = fence.group(1), fence.group(2)
            code_lines = []
            i += 1
            closed = False
            while i < n:
                if lines[i].strip().startswith(marker):
                    closed = True
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            code = "\n".join(code_lines)
            text.insert("end", "  %s  " % (lang or "code"), base + ("md_code_head",))
            if code_actions and (closed or not streaming):
                for label, cb in code_actions:
                    btn = tk.Label(text, text=label, font=(UI_FONT, 8), fg="#0b57d0",
                                   bg="#eaeef2", cursor="hand2", padx=4)
                    btn.bind("<Button-1>", lambda e, c=code, l=lang, f=cb: f(c, l))
                    text.window_create("end", window=btn)
                    text.insert("end", " ", base + ("md_code_head",))
            text.insert("end", "\n", base + ("md_code_head",))
            text.insert("end", (code or " ") + "\n", base + ("md_code",))
            continue

        if not stripped:
            text.insert("end", "\n", base)
            i += 1
            continue

        h = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if h:
            level = min(len(h.group(1)), 3)
            _insert_inline(text, h.group(2).rstrip("#").strip(), base + ("md_h%d" % level,))
            text.insert("end", "\n", base)
            i += 1
            continue

        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            text.insert("end", "─" * 30 + "\n", base + ("md_hr",))
            i += 1
            continue

        if stripped.startswith("|"):
            if re.match(r"^\|?\s*:?-{2,}", stripped):  # 表格分隔行
                i += 1
                continue
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            text.insert("end", "  " + "  │  ".join(cells) + "\n", base + ("md_table",))
            i += 1
            continue

        if stripped.startswith(">"):
            _insert_inline(text, "▎" + stripped.lstrip("> "), base + ("md_quote",))
            text.insert("end", "\n", base)
            i += 1
            continue

        li = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
        if li:
            indent = len(li.group(1).replace("\t", "    ")) // 2
            bullet = "•" if li.group(2) in "-*+" else li.group(2)
            text.insert("end", "    " * indent + bullet + " ", base + ("md_li",))
            _insert_inline(text, li.group(3), base + ("md_li",))
            text.insert("end", "\n", base)
            i += 1
            continue

        _insert_inline(text, line, base)
        text.insert("end", "\n", base)
        i += 1
