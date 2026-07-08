#!/usr/bin/env python3
"""为 target.md 文件添加缺失的 # 标题前缀"""

from pathlib import Path

BASE = Path(r"D:\drzqr\Documents\GitHub\BilingualRanobeReader\data\chapters")

# (book_id, vol, chapter_id)
fixes = [
    ("2580", "vol_002", "107333"),
    ("2580", "vol_004", "125139"),
    ("2580", "vol_014", "156876"),
    ("2580", "vol_015", "161888"),
    ("2580", "vol_016", "167918"),
    ("2930", "vol_001", "118359"),
    ("2930", "vol_007", "150276"),
    ("2930", "vol_013", "169559"),
]

fixed = 0
for book_id, vol, ch_id in fixes:
    for sub in ("raw", "repaired"):
        fp = BASE / book_id / vol / sub / f"{ch_id}.target.md"
        if not fp.exists():
            print(f"  [skip] 不存在: {fp}")
            continue
        text = fp.read_text(encoding="utf-8")
        first_line = text.split("\n")[0]
        if first_line.startswith("# "):
            print(f"  [ok] 已有#: {fp.name}")
            continue
        new_text = "# " + text
        fp.write_text(new_text, encoding="utf-8")
        print(f'  [fix] 添加#: {fp.name}  ("{first_line}")')
        fixed += 1

print(f"\n完成！共修复 {fixed} 个文件")
