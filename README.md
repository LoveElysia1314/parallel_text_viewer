# Parallel Text Viewer

把两份逐行平行文本、作品目录和图片构建为可离线部署的静态阅读器。

本项目只负责展示层，不决定源文档如何对齐。调用方可以在构建前临时物化文本；`working_dir` 与 `asset_data_root` 可分离，使章节中间文件位于临时目录，而 Catalog 和图片继续从真实素材目录读取。

## Python API

```python
from parallel_text_viewer.core import BuildOptions, build_from_data

result = build_from_data(
    BuildOptions(
        data_root="data",
        asset_data_root="data",
        working_dir="temporary/chapters/book-id",
        output_dir="reader/book-id",
        book_id="book-id",
    )
)
assert result.success
```

临时章节结构：

```text
temporary/chapters/{book_id}/vol_NNN/paired/
├── {chapter_id}.source.md
└── {chapter_id}.target.md
```

`paired/` 可以在构建结束后整体删除。配置类名为 `ViewerConfig`，生成配置不携带发布版本标签；已淘汰的配置需重新生成。

## 开发

```bash
uv sync --group dev
uv run pytest -q
```

MIT License。
