# Parallel Text Viewer — 与 BilingualRanobeReader 集成说明

> 撰写日期：2026-05-21 | 对应 `parallel_text_viewer` v0.7.0

---

## 数据流全景

```
BilingualRanobeReader (数据生产)              parallel-text-viewer (数据消费)
═══════════════════════════                   ═══════════════════════════════

wenku8.net
    │
    ▼ Crawl ──────────────────► data/chapters/{book_id}/vol_xxx/raw/*.source.md
    │
    ▼ Translate ──────────────► data/chapters/{book_id}/vol_xxx/raw/*.target.md
    │
    ▼ Align (sentence_aligner) ► data/chapters/{book_id}/vol_xxx/repaired/*.target.md
    │                            data/chapters/{book_id}/vol_xxx/repaired/*.source.md
    │                            data/chapters/{book_id}/vol_xxx/repaired/*.report.json
    │
    ▼ Manual Review ──────────► (同上 repaired/ 目录)
    │
    ▼ Catalog ────────────────► data/catalogs/{book_id}.json
                                    │
                                    ▼ parallel_text_viewer.build_from_data()
                                              │
                                              ▼ HTML 静态站点
                                          reader/{book_id}/
                                              ├── index.html (书目索引)
                                              └── chapters/*.html (逐章阅读)
```

**说明**：两项目通过共享 `data/` 目录协作。`BilingualRanobeReader` 负责数据生产管线（爬取→翻译→对齐→修复），`parallel-text-viewer` 负责数据消费和 HTML 渲染。

---

## 接口契约：数据目录结构

两项目共同遵守以下目录约定（硬性契约）：

```
data/
├── chapters/{book_id}/
│   └── vol_{XXX}/
│       ├── raw/                      # 对齐前原始数据（本阅读器不消费）
│       │   ├── {chapter_id}.source.md
│       │   └── {chapter_id}.target.md
│       └── repaired/                 # ← 阅读器唯一消费来源
│           ├── {chapter_id}.target.md    # 译文（主文件，用于左侧展示）
│           ├── {chapter_id}.source.md    # 原文（副文件，用于右侧展示）
│           └── {chapter_id}.report.json  # 对齐报告（不用于阅读器）
│
├── catalogs/
│   └── {book_id}.json               # 书目元数据（卷/章结构、作者、封面等）
│
└── images/{book_id}/
    └── vol_{XXX}/
        └── {filename}               # 插图文件
```

### 关键约束

1. **阅读器只消费 `repaired/` 目录** — 原始文件 (`raw/`) 未经对齐，行数不匹配，不可用于阅读器
2. **`*.target.md` = 中文译文**（主文件），**`*.source.md` = 英文原文**（副文件）
3. **`chapter_id` = wenku8 的纯数字章节 ID**，是两项目间最基础的标识契约

---

## 已实现的需求清单

以下需求来自 [REQUIREMENTS_FOR_VIEWER_INTEGRATION.md]，当前均由 `BilingualRanobeReader` 实现：

| 需求                                               | 状态 | 实现位置                                                 |
| -------------------------------------------------- | ---- | -------------------------------------------------------- |
| Catalog 字段标准化 (author/description/cover/tags) | ✅   | `models.py` + `fetch_book_metadata()`                    |
| Catalog 版本号 + `status_fields`                   | ✅   | `models.py` v2.0                                         |
| 批量对齐进度报告                                   | ✅   | `batch_align_all_volumes()` in `pipeline_service.py`     |
| 对齐报告聚合                                       | ✅   | `aggregate_alignment_reports()` in `pipeline_service.py` |
| 对齐后自动更新 catalog                             | ✅   | `batch_align_chapter()` 自动设 status[2]                 |
| 一键构建阅读器                                     | ✅   | `build_viewer()` in `pipeline_service.py`                |
| GUI 一键生成 + 单本选择                            | ✅   | `FileTreeWindow.generate_all_viewers()`                  |
| 卷层级批量操作                                     | ✅   | `batch_align_all_volumes()`                              |
| 全自动管线                                         | ✅   | `scripts/pipeline_one_shot.py`                           |
| 本地预览服务器                                     | ✅   | `scripts/serve_output.py`                                |
| 书页元数据提取 (作者/简介)                         | ✅   | `WenKu8Crawler.fetch_book_metadata()`                    |
| 独立元数据更新脚本                                 | ✅   | `scripts/fetch_metadata.py`                              |

---

## 可选实现方案

### 方案 A：通过 `build_from_data()` 直接调用（推荐）

这是最简单的方式。`BilingualRanobeReader` 的 `build_viewer()` 已封装此调用：

```python
from parallel_text_viewer.core import build_from_data, BuildOptions

result = build_from_data(BuildOptions(
    data_root=Path("data"),
    output_dir=Path("reader/2930"),
    book_id="2930",
    copy_images=True,
    preserve_image_structure=True,
))

if result.success:
    print(f"HTML 已生成: {result.output_dir}")
```

### 方案 B：通过 CLI 调用（子进程方式）

若需从 shell 脚本或其他语言调用：

```bash
python -m parallel_text_viewer gen-config \
    --book-id 2930 \
    --title "Book Title" \
    --working-dir ./data/chapters/2930 \
    -o output/config.json

python -m parallel_text_viewer book_index \
    --index output/config.json \
    -d output/
```

---

## 配置说明

### `BuildOptions` 参数

| 参数                       | 类型 | 默认   | 说明                                           |
| -------------------------- | ---- | ------ | ---------------------------------------------- |
| `data_root`                | Path | (必填) | 数据根目录（含 chapters/, catalogs/, images/） |
| `output_dir`               | Path | (必填) | HTML 输出目录                                  |
| `book_id`                  | str  | (必填) | 作品 ID                                        |
| `title`                    | str  | `""`   | 作品标题（留空则从 catalog 自动读取）          |
| `validate_config`          | bool | True   | 构建前校验配置文件                             |
| `copy_images`              | bool | True   | 复制插图到输出目录                             |
| `preserve_image_structure` | bool | True   | 保留插图目录结构                               |
| `search_recursive_images`  | bool | False  | 递归搜索插图                                   |

### `_scan_repaired_structure()` 扫描逻辑

阅读器通过 `StandardConfigGenerator._scan_repaired_structure()` 发现章节：

1. 遍历 `working_dir/vol_*/` 目录
2. 只使用 `repaired/` 子目录（跳过 `raw/`）
3. 收集 `*.target.md`（主文件）和 `*.source.md`（副文件）
4. 从 catalog 中获取章节的真实标题（若存在）
5. 跳过没有 `repaired/` 目录的卷

---

## 常见问题

### Q: 为什么某些卷没有出现在 HTML 中？

卷缺少 `repaired/` 目录。阅读器只消费对齐后的文件，未对齐的卷（仅有 `raw/` 无 `repaired/`）会被静默跳过。

**解决**：在 `BilingualRanobeReader` 中对缺失的卷执行对齐：

```bash
python -m sentence_aligner --project data --novel 2930
```

### Q: 行数不对齐怎么办？

阅读器内部对行数不匹配做 padding 处理（短的一侧补空行），但 padding 会导致空白区域。建议先在 `sentence_aligner` 中修复对齐异常后再生成阅读器。

### Q: 如何一次性完成全流程？

```bash
python scripts/pipeline_one_shot.py 2930
```

等效于：爬取 → 翻译 → 对齐 → 生成阅读器。

---

## 版本兼容性

| BilingualRanobeReader 版本 | parallel-text-viewer 版本 | 兼容性                 |
| -------------------------- | ------------------------- | ---------------------- |
| ≥ 0.6.0                    | 0.7.0                     | ✅ 完整兼容            |
| 0.5.x                      | 0.6.x                     | ⚠️ 需迁移 catalog 格式 |

当前 `parallel_text_viewer` 已安装为 git 链接（`pip install -e`），更新方式：

```bash
cd D:\drzqr\Documents\GitHub\parallel_text_viewer
git pull
pip install -e .
```
