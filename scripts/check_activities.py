#!/usr/bin/env python3
"""巡检活动数据：标出即将截止（<=3 天）与已过期活动，校验必填字段。

用法：python3 scripts/check_activities.py
退出码：0 正常；1 有过期活动需归档或字段缺失。
后续扩展：抓取厂商官方活动页做变化检测，候选活动进待核队列。
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["vendor", "title", "type", "quota", "conditions", "end", "checked"]


def main() -> int:
    data = json.loads((ROOT / "data" / "activities.json").read_text(encoding="utf-8"))
    today = date.today()
    problems = 0
    for act in data["activities"]:
        missing = [f for f in REQUIRED if not act.get(f)]
        if missing:
            print(f"[字段缺失] {act.get('vendor', '?')}: {missing}")
            problems += 1
            continue
        days = (date.fromisoformat(act["end"]) - today).days
        if days < 0:
            print(f"[已过期] {act['vendor']} {act['title']}（截止 {act['end']}）→ 归档下线")
            problems += 1
        elif days <= 3:
            print(f"[即将截止] {act['vendor']} {act['title']}（剩 {days} 天）")
        else:
            print(f"[进行中] {act['vendor']} {act['title']}（剩 {days} 天）")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
