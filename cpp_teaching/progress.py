# -*- coding: utf-8 -*-
"""学习进度：每种语言独立记录当前位置，完成记录按 “语言_课程ID” 保存。

数据格式（兼容旧版自动迁移）::

    {
      "positions": {"python": {"lesson": 3, "step": 1}, ...},
      "completed_lessons": {"python_3": {"name": ..., "completed_at": ..., "language": ...}},
      "last_language": "python",
      "start_date": "..."
    }
"""

import json
import os
import threading
from datetime import datetime

from app_paths import data_file

PROGRESS_FILE = data_file("progress.json")
_lock = threading.RLock()
_cache = {"data": None}


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _load():
    with _lock:
        if _cache["data"] is not None:
            return _cache["data"]
        data = {}
        if os.path.exists(PROGRESS_FILE):
            try:
                with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f) or {}
            except Exception:
                data = {}
        data.setdefault("completed_lessons", {})
        data.setdefault("start_date", _now())
        if "positions" not in data:  # 旧格式迁移：只有一个全局位置
            data["positions"] = {}
            old_lang = data.get("language")
            if old_lang:
                data["positions"][old_lang] = {"lesson": data.get("current_lesson", 0),
                                               "step": data.get("current_step", 0)}
                data["last_language"] = old_lang
            for k in ("current_lesson", "current_step", "language"):
                data.pop(k, None)
        _cache["data"] = data
        return data


def _save():
    with _lock:
        data = _cache["data"]
        if data is None:
            return
        tmp = PROGRESS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, PROGRESS_FILE)


# ---------------- 位置 ----------------

def save_current_pos(lesson_id, step_idx, lang="cpp"):
    with _lock:
        data = _load()
        data["positions"][lang] = {"lesson": lesson_id, "step": step_idx}
        data["last_language"] = lang
        _save()


def load_current_pos(lang="cpp"):
    pos = _load()["positions"].get(lang) or {}
    return pos.get("lesson"), pos.get("step", 0)


def get_last_language(default="python"):
    return _load().get("last_language") or default


# ---------------- 完成记录 ----------------

def mark_lesson_completed(lesson_id, lesson_name, lang="cpp"):
    with _lock:
        data = _load()
        data["completed_lessons"]["%s_%s" % (lang, lesson_id)] = {
            "name": lesson_name, "completed_at": _now(), "language": lang}
        _save()
        return data


def unmark_lesson(lesson_id, lang="cpp"):
    with _lock:
        data = _load()
        data["completed_lessons"].pop("%s_%s" % (lang, lesson_id), None)
        _save()


def is_completed(lesson_id, lang="cpp"):
    return "%s_%s" % (lang, lesson_id) in _load()["completed_lessons"]


def completed_ids(lang):
    prefix = lang + "_"
    out = set()
    for k in _load()["completed_lessons"]:
        if k.startswith(prefix):
            try:
                out.add(int(k[len(prefix):]))
            except ValueError:
                pass
    return out


def get_completed_count(lang="cpp", valid_ids=None):
    ids = completed_ids(lang)
    if valid_ids is not None:
        ids &= set(valid_ids)
    return len(ids)


# ---------------- 兼容旧接口 ----------------

def load_progress(lang="cpp"):
    return _load()


def save_progress(progress):
    with _lock:
        _cache["data"] = progress
        _save()


def get_current_lesson(lang="cpp"):
    return load_current_pos(lang)[0] or 0


def get_progress_data(lang="cpp"):
    return _load()
