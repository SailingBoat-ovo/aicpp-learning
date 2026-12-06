# -*- coding: utf-8 -*-
"""AI 编程学习助手 —— 主程序（Tkinter）。"""

import json
import os
import sys
import tempfile
import threading
import tkinter as tk
import webbrowser
from datetime import date, datetime
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ai_plans
import ai_tutor
from ai_tutor import PROVIDER_PRESETS, generate_tutor_prompt
from app_paths import app_base_dir, data_file
from calendar_data import get_all_stats, get_month_data, get_month_stats, record_study
from chat_panel import ChatPanel
from checker import check_code
from code_editor import CodeEditor, comment_prefix
from i18n import _, _list, get_pref, load_lang_pref, save_lang_pref, set_pref
from languages import available_languages, effective_mode, get_spec, get_tips, load_course
from progress import (completed_ids, get_last_language, is_completed, load_current_pos,
                      mark_lesson_completed, save_current_pos, unmark_lesson)

UI = "Microsoft YaHei UI"
BG = "#f3f5f9"
CARD = "#ffffff"
ACCENT = "#0b57d0"
MUTED = "#6e7781"
BORDER = "#dde3ea"

DRAFTS_FILE = data_file("drafts.json")


def _center(win, parent, w, h):
    win.update_idletasks()
    x = parent.winfo_rootx() + max(0, (parent.winfo_width() - w) // 2)
    y = parent.winfo_rooty() + max(0, (parent.winfo_height() - h) // 2)
    win.geometry("%dx%d+%d+%d" % (w, h, x, y))


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(_("main_title"))
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        w, h = min(1500, int(sw * 0.92)), min(900, int(sh * 0.88))
        self.root.geometry("%dx%d+%d+%d" % (w, h, (sw - w) // 2, max(0, (sh - h) // 2 - 20)))
        self.root.minsize(1100, 660)
        self.root.configure(bg=BG)
        self._set_icon()
        self._setup_style()

        self.lang = get_last_language("python")
        if not get_spec(self.lang):
            self.lang = "python"
        self.lessons, self.phases = [], []
        self.current_lesson = None
        self.current_step_idx = 0
        self.chat = None
        self.chat_visible = False
        self._checking = False
        self._tree_items = {}
        self._lesson_by_iid = {}
        self.drafts = self._load_drafts()

        self._build_ui()
        self._switch_language(self.lang)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind_all("<MouseWheel>", self._on_mousewheel, add="+")
        if not get_pref("welcome_shown"):
            self.root.after(300, self._show_welcome)
        self.root.mainloop()

    # ================================================================ 基础
    def _set_icon(self):
        icon_path = os.path.join(app_base_dir(), "icon.jpg")
        if os.path.exists(icon_path):
            try:
                from PIL import Image, ImageTk
                self._icon = ImageTk.PhotoImage(Image.open(icon_path))
                self.root.iconphoto(True, self._icon)
            except Exception:
                pass

    def _setup_style(self):
        style = ttk.Style()
        for theme in ("vista", "clam"):
            try:
                style.theme_use(theme)
                break
            except tk.TclError:
                continue
        style.configure(".", font=(UI, 9))
        style.configure("TButton", font=(UI, 9), padding=(8, 3))
        style.configure("Accent.TButton", font=(UI, 9, "bold"))
        style.configure("Treeview", font=(UI, 9), rowheight=26)
        style.configure("Treeview.Heading", font=(UI, 9, "bold"))
        style.configure("green.Horizontal.TProgressbar", troughcolor="#e6f4ea", background="#1e8e3e", thickness=6)
        style.configure("blue.Horizontal.TProgressbar", troughcolor="#e8f0fe", background=ACCENT, thickness=6)

    def _on_close(self):
        self._save_draft()
        self._flush_drafts()
        if self.chat is not None and self.chat.handle is not None:
            self.chat.handle.cancel()
        self.root.destroy()

    # ---------------------------------------------------------- 草稿
    def _load_drafts(self):
        try:
            with open(DRAFTS_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    def _flush_drafts(self):
        try:
            with open(DRAFTS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.drafts, f, ensure_ascii=False)
        except OSError:
            pass

    def _draft_key(self):
        if not self.current_lesson:
            return None
        return "%s:%s:%s" % (self.lang, self.current_lesson["id"], self.current_step_idx)

    def _save_draft(self):
        key = self._draft_key()
        if not key or not hasattr(self, "editor"):
            return
        code = self.editor.get()
        step = self._step()
        template = (step or {}).get("exercise", {}).get("template", "")
        if code.strip() and code.strip() != template.strip():
            self.drafts[key] = code
        else:
            self.drafts.pop(key, None)

    # ================================================================ 界面
    def _build_ui(self):
        if hasattr(self, "main") and self.main.winfo_exists():
            self.main.destroy()
            self.chat = None
        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(fill=tk.BOTH, expand=True)
        self._build_topbar(self.main)

        self.status = tk.Label(self.main, text="", anchor=tk.W, bg="#e9edf3", fg=MUTED,
                               font=(UI, 9), padx=10, pady=3)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        self.paned = ttk.PanedWindow(self.main, orient=tk.HORIZONTAL)
        self.paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 6))

        left = tk.Frame(self.paned, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        self._build_tree(left)
        self.paned.add(left, weight=1)

        center = tk.Frame(self.paned, bg=BG)
        self._build_content(center)
        self.paned.add(center, weight=4)

        self.chat_holder = tk.Frame(self.paned, bg=CARD, highlightthickness=1,
                                    highlightbackground=BORDER, width=420)
        self.chat_visible = False
        self.root.after(50, lambda: self._set_sash(0, 270))

    def _set_sash(self, idx, pos):
        try:
            self.paned.sashpos(idx, pos)
        except tk.TclError:
            pass

    def _build_topbar(self, parent):
        top = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER, padx=10, pady=6)
        top.pack(fill=tk.X, padx=8, pady=8)

        tk.Label(top, text=_("lang_label"), bg=CARD, fg="#1f2328", font=(UI, 10, "bold")).pack(side=tk.LEFT)
        self.lang_buttons = {}
        row = tk.Frame(top, bg=CARD)
        row.pack(side=tk.LEFT, padx=(4, 0))
        for spec in available_languages():
            b = tk.Label(row, text=spec["short"], font=(UI, 9), padx=9, pady=3, cursor="hand2",
                         bg="#eef1f5", fg="#1f2328")
            b.pack(side=tk.LEFT, padx=2)
            b.bind("<Button-1>", lambda e, lid=spec["id"]: self._switch_language(lid))
            self.lang_buttons[spec["id"]] = b

        def sep():
            tk.Frame(top, width=1, bg=BORDER).pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=2)

        sep()
        ttk.Button(top, text=_("ai_panel"), command=self._toggle_chat, style="Accent.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(top, text=_("ai_plan"), command=self._ai_plan_course).pack(side=tk.LEFT, padx=2)
        ttk.Button(top, text=_("ai_settings"), command=self._open_ai_settings).pack(side=tk.LEFT, padx=2)
        sep()
        ttk.Button(top, text=_("calendar_btn"), command=self._open_calendar).pack(side=tk.LEFT, padx=2)
        ttk.Button(top, text=_("about_btn"), command=self._show_intro).pack(side=tk.LEFT, padx=2)
        ttk.Button(top, text="EN" if load_lang_pref() == "中文" else "中", width=4,
                   command=self._switch_ui_lang).pack(side=tk.LEFT, padx=2)

        self.progress_label = tk.Label(top, text="", bg=CARD, fg="#1e8e3e", font=(UI, 9, "bold"))
        self.progress_label.pack(side=tk.RIGHT)

    def _sync_lang_buttons(self):
        for lid, b in self.lang_buttons.items():
            if lid == self.lang:
                b.configure(bg=ACCENT, fg="white", font=(UI, 9, "bold"))
            else:
                b.configure(bg="#eef1f5", fg="#1f2328", font=(UI, 9))

    def _build_tree(self, parent):
        tk.Label(parent, text=_("course_catalog"), bg=CARD, fg="#1f2328",
                 font=(UI, 11, "bold")).pack(anchor=tk.W, padx=10, pady=(8, 4))
        self.search_var = tk.StringVar()
        ent = ttk.Entry(parent, textvariable=self.search_var)
        ent.pack(fill=tk.X, padx=8, pady=(0, 6))
        self.search_var.trace_add("write", lambda *a: self._populate_tree())
        tk.Label(parent, text="🔎 " + _("search_lessons"), bg=CARD, fg="#8c959f",
                 font=(UI, 8)).pack(anchor=tk.W, padx=10)

        f = tk.Frame(parent, bg=CARD)
        f.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self.tree = ttk.Treeview(f, show="tree", selectmode="browse")
        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree.tag_configure("done", foreground="#1e8e3e")
        self.tree.tag_configure("phase", font=(UI, 9, "bold"), foreground="#174ea6")
        self.tree.tag_configure("ai", foreground="#8250df")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Button-3>", self._on_tree_menu)

    def _card(self, parent, title=None, right=None):
        outer = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        outer.pack(fill=tk.X, padx=4, pady=(0, 10))
        if title:
            head = tk.Frame(outer, bg=CARD)
            head.pack(fill=tk.X, padx=12, pady=(8, 2))
            tk.Label(head, text=title, bg=CARD, fg="#1f2328", font=(UI, 10, "bold")).pack(side=tk.LEFT)
            if right:
                right(head)
        body = tk.Frame(outer, bg=CARD)
        body.pack(fill=tk.BOTH, expand=True, padx=12, pady=(4, 10))
        return outer, body

    def _build_content(self, parent):
        head = tk.Frame(parent, bg=BG)
        head.pack(fill=tk.X, padx=4)
        self.lesson_title = tk.Label(head, text="", bg=BG, fg="#1f2328", font=(UI, 14, "bold"), anchor=tk.W)
        self.lesson_title.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(head, text=_("reset_step"), command=self._reset_step).pack(side=tk.RIGHT)

        bars = tk.Frame(parent, bg=BG)
        bars.pack(fill=tk.X, padx=4, pady=(4, 8))
        self.step_bar_label = tk.Label(bars, text="", bg=BG, fg=ACCENT, font=(UI, 8), width=12, anchor=tk.W)
        self.step_bar_label.grid(row=0, column=0, sticky="w")
        self.step_bar = ttk.Progressbar(bars, style="blue.Horizontal.TProgressbar", mode="determinate")
        self.step_bar.grid(row=0, column=1, sticky="ew", padx=(0, 12))
        self.course_bar_label = tk.Label(bars, text="", bg=BG, fg="#1e8e3e", font=(UI, 8), width=14, anchor=tk.W)
        self.course_bar_label.grid(row=0, column=2, sticky="w")
        self.course_bar = ttk.Progressbar(bars, style="green.Horizontal.TProgressbar", mode="determinate")
        self.course_bar.grid(row=0, column=3, sticky="ew")
        bars.columnconfigure(1, weight=1)
        bars.columnconfigure(3, weight=1)

        # 可滚动内容区
        wrap = tk.Frame(parent, bg=BG)
        wrap.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0)
        vbar = ttk.Scrollbar(wrap, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vbar.set)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.body = tk.Frame(self.canvas, bg=BG)
        self._body_win = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        body = self.body

        # 概念讲解
        _o, c = self._card(body, "📖 知识讲解")
        self.concept_label = tk.Label(c, text="", bg=CARD, fg="#1f2328", font=(UI, 10),
                                      justify=tk.LEFT, anchor=tk.W, wraplength=700)
        self.concept_label.pack(fill=tk.X)

        # 易错提醒（可折叠）
        self.tips_open = tk.BooleanVar(value=False)
        self.tips_card, tb = self._card(body, None)
        self.tips_toggle = tk.Label(tb, text="", bg=CARD, fg="#9a6700", font=(UI, 9, "bold"),
                                    cursor="hand2", anchor=tk.W)
        self.tips_toggle.pack(fill=tk.X)
        self.tips_toggle.bind("<Button-1>", lambda e: self._toggle_tips())
        self.tips_label = tk.Label(tb, text="", bg=CARD, fg="#57606a", font=(UI, 9),
                                   justify=tk.LEFT, anchor=tk.W, wraplength=700)

        # 示例代码
        def ex_btn(h):
            ttk.Button(h, text=_("copy_to_editor"), command=self._copy_example).pack(side=tk.RIGHT)
        _o, c = self._card(body, _("example_code"), right=ex_btn)
        self.example = CodeEditor(c, readonly=True, height=6, font=("Consolas", 10))
        self.example.pack(fill=tk.X)

        # 练习
        _o, c = self._card(body, _("exercise"))
        self.exercise_label = tk.Label(c, text="", bg=CARD, fg="#1f2328", font=(UI, 10),
                                       justify=tk.LEFT, anchor=tk.W, wraplength=700)
        self.exercise_label.pack(fill=tk.X)
        io = tk.Frame(c, bg=CARD)
        io.pack(fill=tk.X, pady=(8, 0))
        io.columnconfigure(0, weight=1)
        io.columnconfigure(1, weight=1)
        for col, title in ((0, _("input_label")), (1, _("expected_output"))):
            tk.Label(io, text=title, bg=CARD, fg=MUTED, font=(UI, 9, "bold")).grid(row=0, column=col, sticky="w")
        self.io_input = tk.Label(io, text="", bg="#f6f8fa", fg="#1f2328", font=("Consolas", 10),
                                 justify=tk.LEFT, anchor=tk.NW, padx=8, pady=6)
        self.io_input.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        self.io_output = tk.Label(io, text="", bg="#f6f8fa", fg="#1f2328", font=("Consolas", 10),
                                  justify=tk.LEFT, anchor=tk.NW, padx=8, pady=6)
        self.io_output.grid(row=1, column=1, sticky="nsew", padx=(6, 0))

        # 代码编辑器
        def ed_hint(h):
            tk.Label(h, text=_("editor_hint"), bg=CARD, fg="#8c959f", font=(UI, 8)).pack(side=tk.RIGHT)
        _o, c = self._card(body, _("your_code"), right=ed_hint)
        self.mode_label = tk.Label(c, text="", bg=CARD, fg="#9a6700", font=(UI, 9), anchor=tk.W,
                                   justify=tk.LEFT, wraplength=700)
        self.mode_label.pack(fill=tk.X, pady=(0, 6))
        self.editor = CodeEditor(c, height=14, on_run=self._run_check)
        self.editor.pack(fill=tk.BOTH, expand=True)

        self.paste_frame = tk.Frame(c, bg=CARD)
        tk.Label(self.paste_frame, text=_("paste_title"), bg=CARD, fg=MUTED,
                 font=(UI, 9, "bold")).pack(anchor=tk.W, pady=(8, 2))
        self.paste_text = tk.Text(self.paste_frame, height=4, wrap=tk.WORD, font=("Consolas", 10),
                                  bg="#fff8e1", fg="#5c4400", relief=tk.FLAT, padx=8, pady=6,
                                  highlightthickness=1, highlightbackground="#f0d58c")
        self.paste_text.pack(fill=tk.X)

        # 操作按钮
        bar = tk.Frame(c, bg=CARD)
        bar.pack(fill=tk.X, pady=(10, 0))
        self.btn_prev = ttk.Button(bar, text=_("prev_step"), command=self._prev_step)
        self.btn_prev.pack(side=tk.LEFT, padx=(0, 4))
        self.btn_run = ttk.Button(bar, text=_("run_check"), command=self._run_check, style="Accent.TButton")
        self.btn_run.pack(side=tk.LEFT, padx=4)
        ttk.Button(bar, text="🤖 " + _("ai_help").replace("\U0001F916 ", ""), command=self._ask_ai_help).pack(side=tk.LEFT, padx=4)
        ttk.Button(bar, text=_("show_answer"), command=self._show_answer).pack(side=tk.LEFT, padx=4)
        self.btn_preview = ttk.Button(bar, text=_("preview_btn"), command=self._preview_markup)
        self.btn_next = ttk.Button(bar, text=_("next_step"), command=self._next_step, state=tk.DISABLED)
        self.btn_next.pack(side=tk.RIGHT, padx=(4, 0))
        self.btn_skip = ttk.Button(bar, text=_("skip"), command=self._skip_step)
        self.btn_skip.pack(side=tk.RIGHT, padx=4)

        # 检查结果
        _o, c = self._card(body, _("check_result"))
        self.result_text = tk.Text(c, height=3, wrap=tk.WORD, font=("Consolas", 10), relief=tk.FLAT,
                                   padx=10, pady=8, bg="#f6f8fa", state=tk.DISABLED)
        self.result_text.pack(fill=tk.X)

    def _on_canvas_resize(self, e):
        self.canvas.itemconfigure(self._body_win, width=e.width)
        wl = max(300, e.width - 60)
        for lbl in (self.concept_label, self.exercise_label, self.tips_label, self.mode_label):
            lbl.configure(wraplength=wl)

    def _on_mousewheel(self, e):
        w = e.widget
        if not isinstance(w, tk.Misc) or not str(w).startswith(str(self.canvas)):
            return
        if isinstance(w, tk.Text):
            first, last = w.yview()
            if first > 0.0 or last < 1.0:
                return  # 文本框自己能滚动，交给它
        self.canvas.yview_scroll(int(-e.delta / 120) * 3, "units")

    def _set_status(self, s):
        self.status.configure(text=s)

    # ================================================================ 语言与目录
    def _switch_ui_lang(self):
        self._save_draft()
        save_lang_pref("English" if load_lang_pref() == "中文" else "中文")
        self.root.title(_("main_title"))
        was_chat = self.chat_visible
        lesson_id, step = (self.current_lesson or {}).get("id"), self.current_step_idx
        self._build_ui()
        self._switch_language(self.lang, lesson_id=lesson_id, step=step)
        if was_chat:
            self._toggle_chat(force=True)

    def _switch_language(self, lang, lesson_id=None, step=None):
        spec = get_spec(lang)
        if not spec:
            return
        if self.current_lesson:
            self._save_draft()
        self.lang = lang
        base_lessons, base_phases = load_course(lang)
        extra, extra_phases = [], []
        for plan in ai_plans.plans_for(lang):
            extra.extend(plan["lessons"])
            extra_phases.extend(p for p in plan["phases"] if p not in extra_phases)
        self.lessons = base_lessons + extra
        self.phases = base_phases + extra_phases
        self._sync_lang_buttons()
        self.current_lesson = None
        self._update_mode_ui()
        self._populate_tree()

        if lesson_id is None:
            lesson_id, step = load_current_pos(lang)
        target = next((l for l in self.lessons if l["id"] == lesson_id), None)
        if target is None and self.lessons:
            done = completed_ids(lang)
            target = next((l for l in self.lessons if l["id"] not in done), self.lessons[0])
            step = 0
        if target:
            self._load_lesson(target, step or 0)
        self._update_progress()

    def _update_mode_ui(self):
        spec = get_spec(self.lang) or {}
        mode = effective_mode(self.lang)
        self.mode = mode
        if mode == "inline":
            text = _("mode_inline")
        elif mode == "run":
            import checker
            text = _("mode_run", checker.runner_name(self.lang))
        elif mode == "markup":
            text = _("mode_markup")
        else:
            text = _("mode_paste", spec.get("name", self.lang), spec.get("hint") or "")
        self.mode_label.configure(text=text)
        self.editor.set_lang(self.lang)
        self.example.set_lang(self.lang)
        if mode == "paste":
            self.paste_frame.pack(fill=tk.X, before=self.btn_prev.master)
        else:
            self.paste_frame.pack_forget()
        if mode == "markup":
            self.btn_preview.pack(side=tk.LEFT, padx=4)
        else:
            self.btn_preview.pack_forget()
        tips = get_tips(self.lang)
        self.tips_label.configure(text="\n".join("• " + t for t in tips))
        self._render_tips_toggle()
        if tips:
            self.tips_card.pack(fill=tk.X, padx=4, pady=(0, 10), after=self.concept_label.master.master)
        else:
            self.tips_card.pack_forget()

    def _toggle_tips(self):
        self.tips_open.set(not self.tips_open.get())
        self._render_tips_toggle()

    def _render_tips_toggle(self):
        n = len(get_tips(self.lang))
        arrow = "▾" if self.tips_open.get() else "▸"
        self.tips_toggle.configure(text="%s %s（%d 条，点击%s）" % (
            arrow, _("tips_title"), n, "收起" if self.tips_open.get() else "展开"))
        if self.tips_open.get():
            self.tips_label.pack(fill=tk.X, pady=(6, 0))
        else:
            self.tips_label.pack_forget()

    def _populate_tree(self):
        if not hasattr(self, "tree"):
            return
        q = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        self.tree.delete(*self.tree.get_children())
        self._tree_items, self._lesson_by_iid = {}, {}
        done = completed_ids(self.lang)
        for phase in self.phases:
            items = [l for l in self.lessons if l["phase"] == phase
                     and (not q or q in l["name"].lower() or q in phase.lower())]
            if not items:
                continue
            n_done = sum(1 for l in items if l["id"] in done)
            is_ai = phase.startswith("🧠")
            pid = self.tree.insert("", tk.END, text="%s  (%d/%d)" % (phase, n_done, len(items)),
                                   open=True, tags=("phase", "ai") if is_ai else ("phase",))
            for idx, lesson in enumerate(items):
                lid = lesson["id"]
                mark = "✅ " if lid in done else "○ "
                num = self.lessons.index(lesson) + 1
                iid = self.tree.insert(pid, tk.END, text="%s%d. %s" % (mark, num, lesson["name"]),
                                       tags=("done",) if lid in done else ())
                self._tree_items[lid] = iid
                self._lesson_by_iid[iid] = lesson
        self._select_current_in_tree()

    def _select_current_in_tree(self):
        if self.current_lesson and self.current_lesson["id"] in self._tree_items:
            iid = self._tree_items[self.current_lesson["id"]]
            self._suppress_select = True
            self.tree.selection_set(iid)
            self.tree.see(iid)
            self.root.after(10, lambda: setattr(self, "_suppress_select", False))

    def _on_select(self, e):
        if getattr(self, "_suppress_select", False):
            return
        sel = self.tree.selection()
        if not sel:
            return
        lesson = self._lesson_by_iid.get(sel[0])
        if lesson and (not self.current_lesson or lesson["id"] != self.current_lesson["id"]):
            self._save_draft()
            self._load_lesson(lesson, 0)

    def _on_tree_menu(self, e):
        iid = self.tree.identify_row(e.y)
        if not iid:
            return
        menu = tk.Menu(self.root, tearoff=0)
        lesson = self._lesson_by_iid.get(iid)
        if lesson:
            if is_completed(lesson["id"], self.lang):
                menu.add_command(label="取消完成标记", command=lambda: self._set_done(lesson, False))
            else:
                menu.add_command(label="标记为已完成", command=lambda: self._set_done(lesson, True))
        phase = lesson["phase"] if lesson else self.tree.item(iid, "text").rsplit("  (", 1)[0]
        plan = ai_plans.plan_of_phase(phase)
        if plan:
            menu.add_separator()
            menu.add_command(label="🗑 删除这个 AI 规划（%d 节课）" % len(plan["lessons"]),
                             command=lambda: self._delete_plan(plan))
        if menu.index("end") is not None:
            menu.tk_popup(e.x_root, e.y_root)

    def _set_done(self, lesson, done):
        if done:
            mark_lesson_completed(lesson["id"], lesson["name"], self.lang)
        else:
            unmark_lesson(lesson["id"], self.lang)
        self._populate_tree()
        self._update_progress()

    def _delete_plan(self, plan):
        if not messagebox.askyesno("删除 AI 规划", "确定删除「%s」生成的 %d 节课吗？" % (
                plan.get("title") or "AI 规划", len(plan["lessons"])), parent=self.root):
            return
        ai_plans.delete_plan(plan["slot"])
        cur = self.current_lesson["id"] if self.current_lesson else None
        ids = {l["id"] for l in plan["lessons"]}
        self._switch_language(self.lang, lesson_id=None if cur in ids else cur,
                              step=None if cur in ids else self.current_step_idx)

    # ================================================================ 课程与步骤
    def _step(self):
        if not self.current_lesson:
            return None
        steps = self.current_lesson.get("steps", [])
        if 0 <= self.current_step_idx < len(steps):
            return steps[self.current_step_idx]
        return None

    def _load_lesson(self, lesson, step=0):
        self.current_lesson = lesson
        steps = lesson.get("steps", [])
        self._load_step(max(0, min(step or 0, len(steps) - 1)))
        self._select_current_in_tree()

    def _load_step(self, idx, use_draft=True):
        lesson = self.current_lesson
        if not lesson:
            return
        steps = lesson.get("steps", [])
        if not steps:
            return
        self.current_step_idx = idx
        step = steps[idx]
        total = len(steps)
        pos = self.lessons.index(lesson) + 1 if lesson in self.lessons else lesson["id"]
        self.lesson_title.configure(text="第 %d 课 · %s" % (pos, lesson["name"]))
        self.step_bar.configure(maximum=total, value=idx + 1)
        self.step_bar_label.configure(text=_("step_fmt", idx + 1, total))

        self.concept_label.configure(text=step.get("concept", "").strip())
        ex_code = step.get("example") or ""
        self.example.set(ex_code or _("no_example"))
        self.example.fit_height(2, 18)

        ex = step.get("exercise", {})
        desc = ex.get("description", "").strip()
        self.exercise_label.configure(text=desc)
        self.io_input.configure(text=ex.get("sample_input") or _("no_sample_input"))
        out = ex.get("sample_output") or ""
        if self.mode == "markup":
            req = ex.get("required") or []
            out = "需要包含：\n" + "\n".join("  " + r for r in req) if req else "（结构检查）"
        self.io_output.configure(text=out or "（开放练习，无固定输出）")

        key = self._draft_key()
        draft = self.drafts.get(key) if use_draft else None
        template = ex.get("template") or ""
        if not template:
            p = comment_prefix(self.lang)
            template = "%s 在这里编写代码%s\n" % (p, {"/*": " */", "<!--": " -->"}.get(p, ""))
        self.editor.set(draft if draft is not None else template)
        if draft is not None:
            self._set_status("已恢复你上次在这一步写的代码（点「重置此节」可恢复模板）")
        self.paste_text.delete("1.0", tk.END)
        self._show_result(None, "")

        last = idx + 1 >= total
        self.btn_prev.configure(state=tk.NORMAL if idx > 0 else tk.DISABLED)
        self.btn_next.configure(state=tk.DISABLED, text=_("finish_lesson") if last else _("next_step"))
        self.canvas.yview_moveto(0)
        save_current_pos(lesson["id"], idx, self.lang)

    def _reset_step(self):
        key = self._draft_key()
        if key:
            self.drafts.pop(key, None)
        self._load_step(self.current_step_idx, use_draft=False)
        self._set_status("已重置为初始模板")

    def _copy_example(self):
        step = self._step()
        if not step or not step.get("example"):
            return
        cur = self.editor.get().strip()
        tpl = (step.get("exercise", {}).get("template") or "").strip()
        if cur and cur != tpl and not messagebox.askyesno("覆盖代码", "编辑器里已有代码，确定用示例代码替换吗？", parent=self.root):
            return
        self.editor.set(step["example"])
        self.editor.focus()

    # ---------------------------------------------------------- 运行检查
    def _run_check(self):
        step = self._step()
        if not step or self._checking:
            return
        ex = step.get("exercise", {})
        code = self.editor.get()
        if not code.strip():
            self._show_result(False, _("check_no_code"))
            return
        mode = self.mode
        if ex.get("manual"):
            self._save_draft()
            record_study(lang=self.lang, run_check=True)
            self._show_result(True, "✅ 已记录你的代码。\n本题依赖浏览器 / 框架 / 外部环境，程序内无法自动运行，"
                                    "请按题目说明在本地验证效果。\n想让 AI 老师帮你看看代码？点「🤖 AI帮我」。")
            self.btn_next.configure(state=tk.NORMAL)
            return
        pasted = self.paste_text.get("1.0", tk.END).strip()
        if mode == "paste" and not pasted:
            spec = get_spec(self.lang) or {}
            self._show_result(False, "请先在本地运行代码（%s），把输出粘贴到下方“运行输出”框里，再点检查。"
                              % (spec.get("hint") or "用你的编译器"))
            self.paste_text.focus_set()
            return
        open_ex = bool(ex.get("open")) or (not (ex.get("sample_output") or "").strip() and mode != "markup")
        self._save_draft()
        self._checking = True
        self.btn_run.configure(state=tk.DISABLED, text=_("running"))
        self._show_result(None, _("running"))
        lang, lesson_id, step_idx = self.lang, self.current_lesson["id"], self.current_step_idx

        def worker():
            passed, msg = check_code(lang, code, ex.get("sample_input", ""), ex.get("sample_output", ""),
                                     run_mode=mode, required=ex.get("required") or (),
                                     pasted_output=pasted, open_exercise=open_ex)
            self.root.after(0, lambda: done(passed, msg))

        def done(passed, msg):
            self._checking = False
            self.btn_run.configure(state=tk.NORMAL, text=_("run_check"))
            # 用户可能已经切换到别的课程/步骤
            if (self.lang, (self.current_lesson or {}).get("id"), self.current_step_idx) != (lang, lesson_id, step_idx):
                return
            self._show_result(passed, msg)
            record_study(lang=lang, run_check=True)
            if passed:
                self.btn_next.configure(state=tk.NORMAL)
                self.btn_next.focus_set()
                self._set_status("✅ 通过！按「%s」继续" % self.btn_next.cget("text"))
            else:
                self._set_status("❌ 没通过，可以点「🤖 AI帮我」让 AI 老师给点提示")

        threading.Thread(target=worker, daemon=True).start()

    def _show_result(self, passed, msg):
        colors = {True: ("#e6f4ea", "#1e4620"), False: ("#fdecea", "#7a1c1c"), None: ("#f6f8fa", "#1f2328")}
        bg, fg = colors[passed]
        t = self.result_text
        t.configure(state=tk.NORMAL, bg=bg, fg=fg)
        t.delete("1.0", tk.END)
        t.insert("1.0", msg or _("result_placeholder"))
        lines = int(t.index("end-1c").split(".")[0])
        t.configure(height=max(3, min(18, lines)), state=tk.DISABLED)

    def _show_answer(self):
        step = self._step()
        if not step:
            return
        ex = step.get("exercise", {})
        answer = ex.get("answer")
        mode = self.mode
        cur = self.editor.get().strip()
        tpl = (ex.get("template") or "").strip()
        if cur and cur != tpl and not messagebox.askyesno(
                "查看答案", "查看答案会替换编辑器中的代码，确定吗？\n（建议先试试「🤖 AI帮我」获取提示）", parent=self.root):
            return
        if answer:
            self.editor.set(answer)
            self._show_result(None, "已载入参考答案。读懂每一行后，点「运行检查」验证一下吧！")
        elif mode == "markup":
            p = comment_prefix(self.lang)
            end = {"/*": " */", "<!--": " -->"}.get(p, "")
            self.editor.set("%s 需要包含：%s%s\n" % (p, ", ".join(ex.get("required") or []), end) + self.editor.get())
            self._show_result(None, "已在编辑器顶部列出需要包含的元素。")
        else:
            p = comment_prefix(self.lang)
            expected = ex.get("sample_output") or "（开放练习，无固定输出）"
            self.editor.set(self.editor.get() + "\n\n%s 期望输出：\n" % p +
                            "\n".join("%s   %s" % (p, l) for l in expected.split("\n")))
            self._show_result(None, "本题暂无参考代码，已在代码末尾附上期望输出。\n可以点「🤖 AI帮我」让 AI 老师一步步引导你。")
        self.btn_next.configure(state=tk.NORMAL)

    def _preview_markup(self):
        code = self.editor.get()
        if self.lang == "css":
            html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>%s</style></head><body>"
                    "<h1 class='title'>标题 .title</h1><p>段落 p</p><div class='box'>.box</div>"
                    "<div class='card'>.card <span class='badge'>.badge</span></div>"
                    "<button class='btn'>.btn</button><ul class='menu'><li class='menu__item'>item</li>"
                    "<li class='menu__item menu__item--active'>active</li></ul></body></html>" % code)
        else:
            html = code
        path = os.path.join(tempfile.gettempdir(), "ai_tutor_preview.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        webbrowser.open("file:///" + path.replace("\\", "/"))

    # ---------------------------------------------------------- 导航
    def _prev_step(self):
        if self.current_lesson and self.current_step_idx > 0:
            self._save_draft()
            self._load_step(self.current_step_idx - 1)

    def _next_step(self):
        if not self.current_lesson:
            return
        self._save_draft()
        steps = self.current_lesson.get("steps", [])
        if self.current_step_idx + 1 < len(steps):
            record_study(lang=self.lang, steps_done=1)
            self._load_step(self.current_step_idx + 1)
        else:
            self._complete_lesson()

    def _skip_step(self):
        if not self.current_lesson:
            return
        self._save_draft()
        steps = self.current_lesson.get("steps", [])
        if self.current_step_idx + 1 < len(steps):
            self._load_step(self.current_step_idx + 1)
        else:
            self._goto_next_lesson()

    def _goto_next_lesson(self):
        idx = self.lessons.index(self.current_lesson) if self.current_lesson in self.lessons else -1
        if 0 <= idx + 1 < len(self.lessons):
            self._load_lesson(self.lessons[idx + 1], 0)
            return True
        return False

    def _complete_lesson(self):
        lesson = self.current_lesson
        mark_lesson_completed(lesson["id"], lesson["name"], self.lang)
        record_study(lang=self.lang, lessons_done=1, steps_done=1)
        self._populate_tree()
        self._update_progress()
        if self._goto_next_lesson():
            self._set_status(_("lesson_done_status", lesson["name"]))
        else:
            self._set_status(_("all_done"))
            messagebox.showinfo(_("congrats_title"), _("all_done"), parent=self.root)

    def _update_progress(self):
        valid = {l["id"] for l in self.lessons}
        count = len(completed_ids(self.lang) & valid)
        total = len(self.lessons)
        pct = count * 100.0 / total if total else 0
        self.progress_label.configure(text=_("progress_fmt", count, total, pct))
        self.course_bar.configure(maximum=max(1, total), value=count)
        self.course_bar_label.configure(text="课程 %d/%d" % (count, total))

    # ================================================================ AI 助教
    def _get_context(self):
        step = self._step()
        if not step:
            return ""
        spec = get_spec(self.lang) or {}
        ex = step.get("exercise", {})
        code = self.editor.get().strip()
        result = self.result_text.get("1.0", tk.END).strip()
        parts = [
            "编程语言：%s" % spec.get("name", self.lang),
            "课程：%s（%s）第 %d/%d 步" % (self.current_lesson["name"], self.current_lesson.get("phase", ""),
                                          self.current_step_idx + 1, len(self.current_lesson.get("steps", []))),
            "知识点：%s" % step.get("concept", "")[:800],
            "练习题：%s" % ex.get("description", "")[:600],
        ]
        if ex.get("sample_input"):
            parts.append("样例输入：\n%s" % ex["sample_input"][:300])
        if ex.get("sample_output"):
            parts.append("期望输出：\n%s" % ex["sample_output"][:300])
        if code:
            parts.append("学生当前代码：\n```%s\n%s\n```" % (self.lang, code[:4000]))
        if result and "运行检查后" not in result:
            parts.append("最近一次检查结果：\n%s" % result[:800])
        return "\n".join(parts)

    def _ensure_chat(self):
        if self.chat is None or not self.chat.winfo_exists():
            for w in self.chat_holder.winfo_children():
                w.destroy()
            self.chat = ChatPanel(self.chat_holder, get_context=self._get_context,
                                  insert_code=self._insert_code_from_ai,
                                  on_close=lambda: self._toggle_chat(force=False),
                                  open_settings=self._open_ai_settings)
            self.chat.pack(fill=tk.BOTH, expand=True)
        return self.chat

    def _toggle_chat(self, force=None):
        show = (not self.chat_visible) if force is None else force
        if show and not self.chat_visible:
            self._ensure_chat()
            self.paned.add(self.chat_holder, weight=2)
            self.chat_visible = True
            self.root.update_idletasks()
            total = self.paned.winfo_width()
            self._set_sash(1, max(700, total - 440))
            self.chat.focus_input()
        elif not show and self.chat_visible:
            self.paned.forget(self.chat_holder)
            self.chat_visible = False

    def _insert_code_from_ai(self, code):
        cur = self.editor.get().strip()
        step = self._step() or {}
        tpl = (step.get("exercise", {}).get("template") or "").strip()
        if cur and cur != tpl:
            if not messagebox.askyesno("插入代码", "用 AI 给出的代码替换编辑器中的内容吗？\n（选“否”则插入到光标位置）",
                                       parent=self.root):
                self.editor.insert_at_cursor(code)
                return
        self.editor.set(code)
        self.editor.focus()

    def _ask_ai_help(self):
        step = self._step()
        if not step:
            messagebox.showinfo("提示", _("enter_lesson"), parent=self.root)
            return
        ex = step.get("exercise", {})
        result = self.result_text.get("1.0", tk.END).strip()
        if "运行检查后" in result:
            result = ""
        prompt = generate_tutor_prompt(self.current_lesson["name"], step.get("concept", ""),
                                       ex.get("description", ""), self.editor.get().strip(), result,
                                       lang=(get_spec(self.lang) or {}).get("name", self.lang))
        self._toggle_chat(force=True)
        chat = self._ensure_chat()
        old = chat.ctx_var.get()
        chat.ctx_var.set(False)  # 提示词里已包含代码，避免重复
        chat.ask(prompt)
        chat.ctx_var.set(old)

    # ---------------------------------------------------------- AI 规划课程
    def _ai_plan_course(self):
        if not ai_tutor.has_active_api_key():
            if messagebox.askyesno("提示", _("plan_need_key") + "\n现在打开 AI 设置吗？", parent=self.root):
                self._open_ai_settings()
            return
        spec = get_spec(self.lang) or {}
        win = tk.Toplevel(self.root)
        win.title(_("plan_title"))
        win.transient(self.root)
        _center(win, self.root, 720, 600)
        win.minsize(560, 480)
        main = ttk.Frame(win, padding=14)
        main.pack(fill=tk.BOTH, expand=True)
        tk.Label(main, text=_("plan_title_label"), font=(UI, 13, "bold"), fg=ACCENT).pack(anchor=tk.W)
        tk.Label(main, text="当前语言：%s。%s" % (spec.get("name"), _("plan_desc")), font=(UI, 9), fg=MUTED,
                 wraplength=660, justify=tk.LEFT).pack(anchor=tk.W, pady=(4, 2))
        tk.Label(main, text=_("plan_example"), font=(UI, 9, "italic"), fg="#8c959f").pack(anchor=tk.W, pady=(0, 6))

        inp = tk.Text(main, height=4, wrap=tk.WORD, font=(UI, 10), padx=8, pady=6, relief=tk.SOLID, bd=1)
        inp.pack(fill=tk.X)
        inp.insert("1.0", _("plan_placeholder") + spec.get("name", ""))
        inp.focus_set()

        tk.Label(main, text="生成过程（实时）", font=(UI, 9, "bold"), fg=MUTED).pack(anchor=tk.W, pady=(10, 2))
        live = tk.Text(main, height=12, wrap=tk.WORD, font=("Consolas", 9), bg="#f6f8fa", relief=tk.FLAT,
                       padx=8, pady=6, state=tk.DISABLED)
        live.pack(fill=tk.BOTH, expand=True)
        status = tk.Label(main, text="", font=(UI, 9), fg=ACCENT, anchor=tk.W, justify=tk.LEFT, wraplength=660)
        status.pack(fill=tk.X, pady=6)
        bf = ttk.Frame(main)
        bf.pack(fill=tk.X)
        state = {"handle": None, "buf": [], "reasoning": 0}

        def append_live(s):
            live.configure(state=tk.NORMAL)
            live.insert(tk.END, s)
            live.see(tk.END)
            live.configure(state=tk.DISABLED)

        def start():
            req = inp.get("1.0", tk.END).strip()
            if len(req) < 4:
                status.configure(text=_("plan_short"), fg="#cf222e")
                return
            live.configure(state=tk.NORMAL)
            live.delete("1.0", tk.END)
            live.configure(state=tk.DISABLED)
            state["buf"] = []
            state["reasoning"] = 0
            go_btn.configure(state=tk.DISABLED)
            status.configure(text=_("plan_thinking"), fg=ACCENT)
            msgs = [{"role": "system", "content": ai_plans.PLAN_SYSTEM_PROMPT},
                    {"role": "user", "content": "编程语言：%s\n学习需求：%s" % (spec.get("name"), req)}]

            def on_delta(text, kind):
                win.after(0, lambda: delta(text, kind))

            def delta(text, kind):
                if not win.winfo_exists():
                    return
                if kind == "reasoning":
                    state["reasoning"] += len(text)
                    status.configure(text="💭 AI 正在思考… %d 字" % state["reasoning"])
                    return
                state["buf"].append(text)
                append_live(text)
                status.configure(text="✍ 正在生成课程… 已接收 %d 字" % sum(map(len, state["buf"])))

            def on_done(full, info):
                win.after(0, lambda: finish(full, None))

            def on_error(msg):
                win.after(0, lambda: finish(None, msg))

            state["handle"] = ai_tutor.stream_chat(msgs, on_delta=on_delta, on_done=on_done, on_error=on_error,
                                                   max_tokens=8192, temperature=0.3)

        def finish(full, err):
            state["handle"] = None
            if not win.winfo_exists():
                return
            go_btn.configure(state=tk.NORMAL)
            if err:
                status.configure(text="❌ " + err, fg="#cf222e")
                return
            try:
                items = ai_plans.parse_plan_json(full)
            except ValueError as e:
                status.configure(text="❌ %s：%s\n可以点击「开始规划」重试，或把需求写得更具体。" % (_("plan_parse_error"), e),
                                 fg="#cf222e")
                return
            plan = ai_plans.create_plan(self.lang, inp.get("1.0", tk.END).strip(), items)
            self._switch_language(self.lang, lesson_id=plan["lessons"][0]["id"], step=0)
            status.configure(text=_("plan_success", len(plan["lessons"])), fg="#1e8e3e")
            win.after(1200, win.destroy)

        def cancel():
            if state["handle"] is not None:
                state["handle"].cancel()
            win.destroy()

        go_btn = ttk.Button(bf, text=_("plan_start"), command=start, style="Accent.TButton")
        go_btn.pack(side=tk.RIGHT)
        ttk.Button(bf, text=_("plan_cancel"), command=cancel).pack(side=tk.RIGHT, padx=6)
        win.protocol("WM_DELETE_WINDOW", cancel)

    # ================================================================ AI 设置
    def _open_ai_settings(self):
        win = tk.Toplevel(self.root)
        win.title(_("settings_title"))
        win.transient(self.root)
        win.grab_set()
        _center(win, self.root, 860, 600)
        win.minsize(760, 520)

        nb = ttk.Notebook(win)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ---- Tab 1：模型管理 ----
        tab1 = ttk.Frame(nb, padding=10)
        nb.add(tab1, text="  模型管理  ")
        left = ttk.Frame(tab1)
        left.pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(left, text="已配置的模型（★ 为默认）", font=(UI, 9, "bold")).pack(anchor=tk.W)
        lb = tk.Listbox(left, width=30, height=16, font=(UI, 10), activestyle="none",
                        selectbackground="#dbe7ff", selectforeground="#1f2328", relief=tk.SOLID, bd=1)
        lb.pack(fill=tk.Y, expand=True, pady=4)
        lbtn = ttk.Frame(left)
        lbtn.pack(fill=tk.X)

        form = ttk.LabelFrame(tab1, text="模型详情", padding=12)
        form.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 0))
        v = {k: tk.StringVar() for k in ("name", "provider", "url", "key", "model")}
        temp_var = tk.DoubleVar(value=0.7)
        tok_var = tk.IntVar(value=ai_tutor.DEFAULT_MAX_TOKENS)

        def row(r, label, widget):
            ttk.Label(form, text=label).grid(row=r, column=0, sticky=tk.W, pady=5)
            widget.grid(row=r, column=1, sticky="ew", pady=5)

        form.columnconfigure(1, weight=1)
        row(0, "显示名称", ttk.Entry(form, textvariable=v["name"]))
        prov = ttk.Combobox(form, textvariable=v["provider"], values=list(PROVIDER_PRESETS), state="readonly")
        row(1, "服务商", prov)
        row(2, "API 地址", ttk.Entry(form, textvariable=v["url"]))
        keyrow = ttk.Frame(form)
        key_entry = ttk.Entry(keyrow, textvariable=v["key"], show="•")
        key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        show = tk.BooleanVar(value=False)
        ttk.Checkbutton(keyrow, text="显示", variable=show,
                        command=lambda: key_entry.configure(show="" if show.get() else "•")).pack(side=tk.LEFT, padx=4)
        row(3, "API Key", keyrow)
        row(4, "模型名称", ttk.Entry(form, textvariable=v["model"]))
        trow = ttk.Frame(form)
        tlabel = ttk.Label(trow, text="0.7", width=4)
        ttk.Scale(trow, from_=0.0, to=1.5, variable=temp_var, orient=tk.HORIZONTAL,
                  command=lambda e: tlabel.configure(text="%.1f" % temp_var.get())).pack(side=tk.LEFT, fill=tk.X, expand=True)
        tlabel.pack(side=tk.LEFT, padx=4)
        row(5, "温度", trow)
        row(6, "最大 Token", ttk.Spinbox(form, from_=256, to=65536, increment=512, textvariable=tok_var, width=10))
        tk.Label(form, text="提示：温度越低回答越稳定；教学场景推荐 0.3~0.8。\n本地 Ollama 无需 API Key。",
                 font=(UI, 8), fg=MUTED, justify=tk.LEFT).grid(row=7, column=0, columnspan=2, sticky=tk.W, pady=(4, 8))
        fbtn = ttk.Frame(form)
        fbtn.grid(row=8, column=0, columnspan=2, sticky="ew")
        test_status = tk.Label(form, text="", font=(UI, 9), justify=tk.LEFT, wraplength=420, anchor=tk.W)
        test_status.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        state = {"id": None, "ids": []}

        def on_provider(e=None):
            p = PROVIDER_PRESETS.get(v["provider"].get())
            if p and p["api_url"]:
                v["url"].set(p["api_url"])
                v["model"].set(p["model"])
                if not v["name"].get().strip() or v["name"].get() in PROVIDER_PRESETS:
                    v["name"].set(v["provider"].get())
        prov.bind("<<ComboboxSelected>>", on_provider)

        def refresh(select=None):
            lb.delete(0, tk.END)
            models = ai_tutor.get_models()
            active = ai_tutor.get_active_model_id()
            state["ids"] = [m["id"] for m in models]
            for m in models:
                star = "★ " if m["id"] == active else "   "
                lb.insert(tk.END, "%s%s" % (star, m.get("name", "未命名")))
            target = select or state["id"] or active
            if target in state["ids"]:
                i = state["ids"].index(target)
                lb.selection_clear(0, tk.END)
                lb.selection_set(i)
                lb.see(i)
                load(target)

        def load(mid):
            m = ai_tutor.get_model(mid)
            if not m:
                return
            state["id"] = mid
            v["name"].set(m.get("name", ""))
            v["provider"].set(m.get("provider_name", "自定义"))
            v["url"].set(m.get("api_url", ""))
            v["key"].set(m.get("api_key", ""))
            v["model"].set(m.get("model", ""))
            temp_var.set(float(m.get("temperature", 0.7)))
            tlabel.configure(text="%.1f" % temp_var.get())
            tok_var.set(int(m.get("max_tokens") or ai_tutor.DEFAULT_MAX_TOKENS))
            test_status.configure(text="")

        def on_pick(e=None):
            sel = lb.curselection()
            if sel:
                load(state["ids"][sel[0]])
        lb.bind("<<ListboxSelect>>", on_pick)

        def form_model():
            try:
                tokens = int(tok_var.get())
            except (tk.TclError, ValueError):
                tokens = ai_tutor.DEFAULT_MAX_TOKENS
            return {"id": state["id"] or "tmp", "name": v["name"].get().strip() or "未命名",
                    "provider_name": v["provider"].get() or "自定义", "api_key": v["key"].get().strip(),
                    "api_url": v["url"].get().strip(), "model": v["model"].get().strip(),
                    "temperature": round(float(temp_var.get()), 2), "max_tokens": tokens}

        def save(quiet=False):
            if not state["id"]:
                return
            m = form_model()
            if not m["api_url"] or not m["model"]:
                messagebox.showwarning("提示", "API 地址和模型名称不能为空", parent=win)
                return False
            ai_tutor.update_model(state["id"], name=m["name"], provider_name=m["provider_name"],
                                  api_key=m["api_key"], api_url=m["api_url"], model_name=m["model"],
                                  temperature=m["temperature"], max_tokens=m["max_tokens"])
            refresh(state["id"])
            if not quiet:
                test_status.configure(text="✅ 已保存", fg="#1e8e3e")
            return True

        def add():
            ok, mid = ai_tutor.add_model("新模型", "DeepSeek", "", PROVIDER_PRESETS["DeepSeek"]["api_url"],
                                         PROVIDER_PRESETS["DeepSeek"]["model"])
            refresh(mid)

        def delete():
            if not state["id"]:
                return
            if not messagebox.askyesno("删除模型", "确定删除「%s」吗？" % v["name"].get(), parent=win):
                return
            ok, msg = ai_tutor.delete_model(state["id"])
            if not ok:
                messagebox.showwarning("提示", msg, parent=win)
                return
            state["id"] = None
            refresh()

        def set_default():
            if state["id"] and save(quiet=True):
                ai_tutor.set_active_model(state["id"])
                refresh(state["id"])
                test_status.configure(text="★ 已设为默认模型", fg="#1e8e3e")

        def test():
            m = form_model()
            if not ai_tutor.model_ready(m):
                test_status.configure(text="❌ 请先填写 API Key", fg="#cf222e")
                return
            test_status.configure(text="⏳ 正在测试连接…（使用当前表单中的配置，不会自动保存）", fg=ACCENT)
            test_btn.configure(state=tk.DISABLED)

            def work():
                ok, msg = ai_tutor.test_model(m)
                win.after(0, lambda: shown(ok, msg))

            def shown(ok, msg):
                if not win.winfo_exists():
                    return
                test_btn.configure(state=tk.NORMAL)
                if ok:
                    test_status.configure(text="✅ 连接成功！模型回复：%s" % msg.strip()[:120], fg="#1e8e3e")
                else:
                    test_status.configure(text="❌ " + msg, fg="#cf222e")
            threading.Thread(target=work, daemon=True).start()

        ttk.Button(lbtn, text="＋ 新建", command=add).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(lbtn, text="删除", command=delete).pack(side=tk.LEFT, padx=4)
        ttk.Button(lbtn, text="★ 设为默认", command=set_default).pack(side=tk.LEFT, padx=4)
        ttk.Button(fbtn, text="💾 保存", command=save, style="Accent.TButton").pack(side=tk.LEFT)
        test_btn = ttk.Button(fbtn, text="🔌 测试连接", command=test)
        test_btn.pack(side=tk.LEFT, padx=8)

        # ---- Tab 2：提示词 ----
        tab2 = ttk.Frame(nb, padding=10)
        nb.add(tab2, text="  %s  " % _("ai_settings_tab_prompt"))
        tk.Label(tab2, text=_("custom_prompt"), font=(UI, 9), fg=MUTED, justify=tk.LEFT).pack(anchor=tk.W)
        ptext = tk.Text(tab2, wrap=tk.WORD, font=(UI, 10), padx=8, pady=6, relief=tk.SOLID, bd=1, undo=True)
        ptext.pack(fill=tk.BOTH, expand=True, pady=6)
        ptext.insert("1.0", ai_tutor.get_system_prompt())
        pb = ttk.Frame(tab2)
        pb.pack(fill=tk.X)
        pstatus = tk.Label(pb, text="", font=(UI, 9), fg="#1e8e3e")
        pstatus.pack(side=tk.LEFT)

        def save_prompt():
            ai_tutor.set_system_prompt(ptext.get("1.0", tk.END))
            pstatus.configure(text="✅ 提示词已保存")

        def reset_prompt():
            ptext.delete("1.0", tk.END)
            ptext.insert("1.0", ai_tutor.DEFAULT_SYSTEM_PROMPT)
            pstatus.configure(text="已恢复默认（记得保存）")
        ttk.Button(pb, text="💾 保存提示词", command=save_prompt, style="Accent.TButton").pack(side=tk.RIGHT)
        ttk.Button(pb, text="恢复默认", command=reset_prompt).pack(side=tk.RIGHT, padx=6)

        def close():
            win.grab_release()
            win.destroy()
            if self.chat is not None and self.chat.winfo_exists():
                self.chat.refresh_models()
        bottom = ttk.Frame(win, padding=(10, 0, 10, 10))
        bottom.pack(fill=tk.X)
        ttk.Button(bottom, text=_("close"), command=close).pack(side=tk.RIGHT)
        win.protocol("WM_DELETE_WINDOW", close)
        refresh()

    # ================================================================ 欢迎 / 关于
    def _show_welcome(self):
        win = tk.Toplevel(self.root)
        win.title(_("welcome_title"))
        win.resizable(False, False)
        win.transient(self.root)
        _center(win, self.root, 560, 320)
        frame = tk.Frame(win, bg="#f0f4ff", padx=30, pady=24)
        frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(frame, text=_("welcome_title_line1"), font=(UI, 16, "bold"), bg="#f0f4ff", fg="#0d47a1").pack(pady=(6, 4))
        tk.Label(frame, text=_("welcome_title_line2"), font=(UI, 11, "bold"), bg="#f0f4ff", fg="#1565c0",
                 wraplength=480).pack(pady=(0, 14))
        tk.Frame(frame, height=2, bg="#bbdefb").pack(fill=tk.X, padx=20)
        tk.Label(frame, text="选好语言 → 读讲解 → 写代码 → Ctrl+Enter 检查\n卡住了就点「🤖 AI 助教」，AI 老师会实时一步步引导你",
                 font=(UI, 10), bg="#f0f4ff", fg="#37474f", justify=tk.CENTER).pack(pady=14)

        def start():
            set_pref("welcome_shown", True)
            win.destroy()
        tk.Button(frame, text=_("welcome_start"), font=(UI, 11, "bold"), bg="#1976d2", fg="white", padx=30,
                  pady=6, bd=0, cursor="hand2", activebackground="#1565c0", activeforeground="white",
                  command=start).pack()
        win.protocol("WM_DELETE_WINDOW", start)

    def _show_intro(self):
        win = tk.Toplevel(self.root)
        win.title(_("intro_title"))
        win.transient(self.root)
        _center(win, self.root, 680, 560)
        txt = tk.Text(win, wrap=tk.WORD, relief=tk.FLAT, padx=24, pady=18, bg="#ffffff")
        sb = ttk.Scrollbar(win, orient=tk.VERTICAL, command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        txt.pack(fill=tk.BOTH, expand=True)
        import md_render
        md_render.configure_tags(txt)
        langs = " / ".join(s["name"] for s in available_languages())
        total = sum(len(load_course(s["id"])[0]) for s in available_languages())
        md = (
            "# %s\n\n"
            "**支持语言**：%s，共 %d 节内置课程。\n\n"
            "## 学习方式\n"
            "- 每节课按「知识讲解 → 示例代码 → 动手练习 → 自动检查」组织\n"
            "- Python 内置运行；检测到 Node.js / JDK / Go / g++ / PHP 时自动编译运行，否则粘贴输出比对\n"
            "- HTML / CSS 进行结构检查，并可一键在浏览器预览\n"
            "- 每种语言单独记住学习位置，代码草稿自动保存\n\n"
            "## AI 功能\n"
            "- **AI 助教**：停靠在右侧，流式实时回答，自动附带当前课程与代码作为上下文\n"
            "- **AI帮我**：把题目、代码、检查结果一起发给 AI，得到针对性提示\n"
            "- **AI 规划**：描述学习目标，实时生成一整套课程并永久保存在目录中\n"
            "- 支持 DeepSeek、通义千问、智谱、Kimi、OpenAI、Gemini、本地 Ollama 等所有 OpenAI 兼容接口\n\n"
            "## 快捷键\n"
            "- `Ctrl+Enter` / `F5` 运行检查 · `Ctrl+/` 注释 · `Tab` / `Shift+Tab` 缩进\n"
            "- AI 助教中 `Enter` 发送、`Shift+Enter` 换行、`Esc` 停止生成\n\n"
            "---\n本程序由人类与 AI 共同研发，完全开源。\n"
        ) % (_("main_title"), langs, total)
        md_render.render(txt, md)
        txt.configure(state=tk.DISABLED)

    # ================================================================ 学习日历
    def _open_calendar(self):
        from calendar import monthrange
        now = datetime.now()
        win = tk.Toplevel(self.root)
        win.title(_("calendar_title"))
        win.resizable(False, False)
        win.transient(self.root)
        _center(win, self.root, 640, 640)
        tk.Label(win, text=_("calendar_title"), font=(UI, 15, "bold"), bg="#1565c0", fg="white",
                 pady=10).pack(fill=tk.X)
        main = tk.Frame(win, bg="#ffffff", padx=20, pady=12)
        main.pack(fill=tk.BOTH, expand=True)
        nav = tk.Frame(main, bg="#ffffff")
        nav.pack(fill=tk.X, pady=(0, 10))
        cur = {"y": now.year, "m": now.month}
        title = tk.Label(nav, text="", font=(UI, 13, "bold"), fg="#0d47a1", bg="#ffffff")
        cal = tk.Frame(main, bg="#ffffff")

        def shift(d):
            m = cur["m"] + d
            cur["y"] += (m - 1) // 12
            cur["m"] = (m - 1) % 12 + 1
            build()

        ttk.Button(nav, text="◀", width=3, command=lambda: shift(-1)).pack(side=tk.LEFT)
        title.pack(side=tk.LEFT, expand=True)
        ttk.Button(nav, text="▶", width=3, command=lambda: shift(1)).pack(side=tk.RIGHT)
        cal.pack(fill=tk.BOTH, expand=True)

        def build():
            for w in cal.winfo_children():
                w.destroy()
            year, month = cur["y"], cur["m"]
            title.configure(text=_("calendar_month_title", year, month))
            data = get_month_data(year, month)
            stats = get_month_stats(year, month)
            grid = tk.Frame(cal, bg="#ffffff")
            grid.pack()
            for col, wd in enumerate(_list("calendar_weekdays")):
                color = "#e74c3c" if col == 6 else "#e67e22" if col == 5 else "#555555"
                tk.Label(grid, text=wd, font=(UI, 9, "bold"), bg="#ffffff", fg=color, width=8).grid(row=0, column=col)
            first_wd, days = monthrange(year, month)  # 周一 = 0
            today = date.today().isoformat()
            for day in range(1, days + 1):
                ds = "%04d-%02d-%02d" % (year, month, day)
                entry = data.get(ds)
                bg, fg = "#ffffff", "#1a1a2e"
                if entry:
                    acts = entry.get("study_minutes", 0)
                    if acts >= 30:
                        bg, fg = "#1b5e20", "white"
                    elif acts >= 15:
                        bg, fg = "#43a047", "white"
                    elif acts >= 5:
                        bg = "#a5d6a7"
                    else:
                        bg = "#e8f5e9"
                pos = first_wd + day - 1
                cell = tk.Frame(grid, bg=bg, width=72, height=56, highlightthickness=2 if ds == today else 1,
                                highlightbackground="#1976d2" if ds == today else "#eeeeee")
                cell.grid(row=pos // 7 + 1, column=pos % 7, padx=1, pady=1)
                cell.pack_propagate(False)
                tk.Label(cell, text=str(day), font=(UI, 10, "bold" if ds == today else "normal"),
                         bg=bg, fg="#1565c0" if ds == today and not entry else fg).pack(anchor=tk.NW, padx=3)
                if entry:
                    lessons = entry.get("lessons_completed", 0)
                    tk.Label(cell, text=("📖 %d课" % lessons) if lessons else "📖", font=(UI, 8),
                             bg=bg, fg=fg).pack(anchor=tk.SE, padx=2)
            box = tk.Frame(cal, bg="#f8f9fa", padx=12, pady=8)
            box.pack(fill=tk.X, pady=(10, 0))
            tk.Label(box, text=_("calendar_stats_month"), font=(UI, 10, "bold"), bg="#f8f9fa", fg="#0d47a1").pack(anchor=tk.W)
            tk.Label(box, text=_("calendar_stat_fmt", stats["total_days"], stats["total_lessons"], stats["total_steps"],
                                 stats["total_checks"]), font=(UI, 9), bg="#f8f9fa", fg="#555555").pack(anchor=tk.W)
            alls = get_all_stats()
            tk.Label(box, text=_("calendar_stats_all") + "：" + _("calendar_stat_all_fmt", alls["total_days"],
                                                                 alls["total_lessons"], alls["total_steps"]),
                     font=(UI, 9), bg="#f8f9fa", fg="#888888").pack(anchor=tk.W)
            tk.Label(box, text="颜色越深表示当天学习活动越多（运行检查、完成步骤都会计入）", font=(UI, 8),
                     bg="#f8f9fa", fg="#9e9e9e").pack(anchor=tk.W, pady=(4, 0))

        build()
        ttk.Button(win, text=_("close"), command=win.destroy).pack(side=tk.RIGHT, padx=20, pady=10)


if __name__ == "__main__":
    App()
