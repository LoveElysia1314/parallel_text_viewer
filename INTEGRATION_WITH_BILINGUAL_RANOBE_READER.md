# 与 BilingualRanobeReader 的集成

> 对应版本：`parallel-text-viewer` v0.7.0

---

## 概述

`parallel-text-viewer` 与 [BilingualRanobeReader](https://github.com/LoveElysia1314/BilingualRanobeReader) 是两个独立但协作的项目：

| 项目                      | 职责                                         |
| ------------------------- | -------------------------------------------- |
| **BilingualRanobeReader** | 数据生产：爬取→翻译→对齐→修复                |
| **parallel-text-viewer**  | 数据消费：读取对齐后的文本，生成 HTML 阅读器 |

两项目通过共享 `data/` 目录协同工作。

---

## 数据契约

```
data/
├── catalogs/
│   └── {book_id}.json             ← 书目元数据
├── chapters/{book_id}/
│   └── vol_{XXX}/
│       └── repaired/              ← 阅读器唯一消费来源
│           ├── {id}.target.md     # 译文（主文件）
│           ├── {id}.source.md     # 原文（副文件）
│           └── {id}.report.json   # 对齐报告（不用于阅读器）
└── images/{book_id}/
    ├── cover.jpg                  ← 封面图
    └── vol_{XXX}/
        └── {chapter_id}/
            └── {id}_{seq}_{name}.jpg
```

### 关键规则

1. 阅读器**只消费 `repaired/` 目录**，`raw/` 中的对齐前文本不被使用
2. `*.target.md` = 译文（主文件），`*.source.md` = 原文（副文件）
3. `chapter_id` 是纯数字 ID，是两项目间的基础标识契约
4. 未对齐的卷（仅有 `raw/` 无 `repaired/`）会被自动跳过

---

## 在 BilingualRanobeReader 中调用

```python
from parallel_text_viewer import build_from_data, BuildOptions

result = build_from_data(BuildOptions(
    data_root="data",
    output_dir="reader/2930",
    book_id="2930",
))

if result.success:
    print(f"HTML 已生成: {result.output_dir}")
```

---

## BuildOptions 参数

| 参数                       | 类型 | 默认 | 说明                              |
| -------------------------- | ---- | ---- | --------------------------------- |
| `data_root`                | Path | 必填 | 数据根目录                        |
| `output_dir`               | Path | 必填 | HTML 输出目录                     |
| `book_id`                  | str  | 必填 | 作品 ID                           |
| `title`                    | str  | `""` | 标题（留空则从 catalog 自动读取） |
| `validate_config`          | bool | True | 构建前校验配置                    |
| `copy_images`              | bool | True | 复制插图到输出目录                |
| `preserve_image_structure` | bool | True | 保留插图目录结构                  |

---

## 常见问题

**Q：某些卷没有出现在 HTML 中？**

A：该卷缺少 `repaired/` 目录。在 BilingualRanobeReader 中对缺失的卷执行对齐即可。

**Q：行数不对齐怎么办？**

A：阅读器会自动补齐短侧空行，但建议先在 `sentence_aligner` 中修复对齐异常。

---

## 版本兼容

| BilingualRanobeReader | parallel-text-viewer | 兼容性                 |
| --------------------- | -------------------- | ---------------------- |
| ≥ 0.6.0               | 0.7.0                | ✅ 完整兼容            |
| 0.5.x                 | 0.6.x                | ⚠️ 需迁移 catalog 格式 |
