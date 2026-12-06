# -*- coding: utf-8 -*-
"""AI 规划课程的持久化（重启后仍然保留）。"""

import json
import os
import re
from datetime import datetime

from app_paths import data_file

PLANS_FILE = data_file("ai_plans.json")
PLAN_ID_BASE = 10000      # AI 课程 id 从 10000 开始，避免与内置课程冲突
PLAN_ID_STRIDE = 100      # 每个规划最多 100 节课

PLAN_SYSTEM_PROMPT = (
    "你是一位资深的编程教育专家。请根据用户的需求，为指定的编程语言生成一份循序渐进的课程计划。\n"
    "只输出一个 JSON 数组，不要输出任何解释文字，不要使用 Markdown 代码块。数组每个元素格式：\n"
    "{\n"
    '  "name": "课程名称",\n'
    '  "phase": "阶段名称（如 基础语法 / 进阶技巧 / 实战项目）",\n'
    '  "concept": "本课核心知识点讲解，150~300 字，可用 \\n 换行",\n'
    '  "example": "可直接运行的完整示例代码",\n'
    '  "exercise_desc": "练习题描述，说明输入输出格式",\n'
    '  "template": "练习的代码骨架（可为空字符串）",\n'
    '  "sample_input": "样例输入（没有输入则为空字符串）",\n'
    '  "sample_output": "对应样例输入时程序应输出的内容，必须确定且唯一"\n'
    "}\n"
    "要求：\n"
    "1. 生成 6~12 节课，每课一个独立知识点，按难度递进；\n"
    "2. 示例代码和练习必须真实可运行，输出确定（不要用随机数、时间、多线程）；\n"
    "3. sample_output 必须与按要求写出的程序在 sample_input 下的输出完全一致；\n"
    "4. C++ 使用 #include <iostream> 与 cout；Python 使用 print()；Java 主类名为 Main；\n"
    "5. 所有说明文字使用中文。"
)


def load_plans():
    if not os.path.exists(PLANS_FILE):
        return []
    try:
        with open(PLANS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_plans(plans):
    tmp = PLANS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(plans, f, ensure_ascii=False, indent=2)
    os.replace(tmp, PLANS_FILE)


def _next_slot(plans):
    used = {p.get("slot", 0) for p in plans}
    slot = 0
    while slot in used:
        slot += 1
    return slot


def parse_plan_json(raw):
    """从模型输出中提取课程 JSON 数组。失败抛出 ValueError。"""
    text = re.sub(r"```[\w]*", "", raw or "")
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end <= start:
        raise ValueError("没有在 AI 回复中找到 JSON 数组")
    chunk = text[start:end + 1]
    try:
        data = json.loads(chunk)
    except ValueError:
        # 常见问题：结尾多余逗号
        data = json.loads(re.sub(r",\s*([\]}])", r"\1", chunk))
    if not isinstance(data, list):
        raise ValueError("AI 返回的不是数组")
    data = [d for d in data if isinstance(d, dict) and d.get("name")]
    if len(data) < 2:
        raise ValueError("课程数量太少，请把学习需求描述得更具体一些")
    return data[:PLAN_ID_STRIDE]


def create_plan(lang, request, items):
    """把 AI 返回的条目转换成课程并保存，返回新的 plan。"""
    plans = load_plans()
    slot = _next_slot(plans)
    title = (request or "").strip().replace("\n", " ")
    title = title[:16] + ("…" if len(title) > 16 else "")
    lessons = []
    for i, item in enumerate(items):
        phase = "🧠 AI规划 · %s · %s" % (title or ("#%d" % (slot + 1)), item.get("phase") or "课程")
        lessons.append({
            "id": PLAN_ID_BASE + slot * PLAN_ID_STRIDE + i,
            "name": str(item.get("name") or "第%d课" % (i + 1)),
            "phase": phase,
            "steps": [{
                "concept": str(item.get("concept") or ""),
                "example": str(item.get("example") or ""),
                "exercise": {
                    "description": str(item.get("exercise_desc") or "请完成本节练习"),
                    "template": str(item.get("template") or ""),
                    "sample_input": str(item.get("sample_input") or ""),
                    "sample_output": str(item.get("sample_output") or ""),
                },
            }],
        })
    phases = []
    for l in lessons:
        if l["phase"] not in phases:
            phases.append(l["phase"])
    plan = {"slot": slot, "lang": lang, "request": request, "title": title,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "lessons": lessons, "phases": phases}
    plans.append(plan)
    save_plans(plans)
    return plan


def delete_plan(slot):
    plans = [p for p in load_plans() if p.get("slot") != slot]
    save_plans(plans)


def plans_for(lang):
    return [p for p in load_plans() if p.get("lang") == lang]


def plan_of_phase(phase):
    for p in load_plans():
        if phase in p.get("phases", []):
            return p
    return None
