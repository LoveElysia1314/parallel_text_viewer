# Parallel Text Viewer

将逐行对应的双语文本生成为离线可浏览的 HTML 站点。支持中英对照、插图嵌入、响应式布局与多卷管理。

**版本**: 0.7.0 | **许可证**: MIT | **Python**: ≥3.7

---

## 简介

Parallel Text Viewer 是一款静态站点生成工具，专为**双语平行文本**设计。它读取对齐好的双语文本文件（如中文—英文），生成可直接在浏览器中离线阅读的 HTML 页面，支持垂直/水平并排、行级同步滚动、阅读设置持久化等功能。

> 本项目是阅读器/展示层，不负责爬取、翻译、对齐。数据由 [BilingualRanobeReader](https://github.com/LoveElysia1314/BilingualRanobeReader) 管线生产。

---

## 功能

| 功能         | 说明                                        |
| ------------ | ------------------------------------------- |
| 双语对照     | 将配对的文本并排显示，支持中文/英文语言切换 |
| 灵活布局     | 纵向/横向并排、同步滚动、单行交换           |
| Markdown     | 自动解析标题、图片链接                      |
| 图片嵌入     | 自动识别并复制插图，支持占位符替换          |
| 行对齐       | 自动检测并补齐不同行数的文本                |
| 离线浏览     | 完全独立的 HTML 页面，无需外部依赖          |
| 多卷管理     | 支持多卷多章节的书籍层级结构                |
| 书页（首页） | 封面、作者、简介、标签、阅读入口            |
| 状态持久化   | 阅读进度、字体、主题等设置自动保存          |
| CLI & API    | 命令行工具与 Python 编程接口                |

---

## 快速开始

### 安装

```bash
git clone https://github.com/LoveElysia1314/parallel-text-viewer.git
cd parallel-text-viewer
pip install -e .
```

### 一键构建

```bash
# 使用默认参数（data/ → output/，book_id=2930）
python scripts/build_from_data.py

# 自定义输入输出
python scripts/build_from_data.py ./data ./output 2930
```

构建完成后打开 `output/index.html` 即可查看。

### 批量构建

```bash
# 构建 data/ 下所有作品
python scripts/build_all.py

# 仅构建指定作品
python scripts/build_all.py --books 2930 2580

# 跳过图片复制
python scripts/build_all.py --no-images

# 构建完成后启动预览服务器
python scripts/build_all.py --serve
```

### 本地预览

```bash
# 为构建产物启动 HTTP 服务
python scripts/serve.py --port 8080 --open
```

---

## 数据源结构

项目读取按以下结构组织的文本数据：

```
data/
├── catalogs/
│   └── {book_id}.json           ← 书目元数据（标题、作者、卷章列表）
├── chapters/
│   └── {book_id}/
│       └── vol_{XXX}/
│           └── repaired/        ← 对齐后的双语文本
│               ├── {id}.target.md    # 译文（如中文）
│               └── {id}.source.md    # 原文（如英文）
└── images/
    └── {book_id}/
        └── vol_{XXX}/
            └── {chapter_id}/
                └── {id}_{seq}_{name}.jpg
```

详细数据格式说明见 [`docs/DATA_STRUCTURE_SPEC.md`](docs/DATA_STRUCTURE_SPEC.md)。

---

## Python API

### 高层接口（推荐）

```python
from parallel_text_viewer import build_from_data, BuildOptions

result = build_from_data(BuildOptions(
    data_root="data",
    output_dir="output",
    book_id="2930",
))

if result.success:
    print(f"✓ 构建成功！输出: {result.output_dir}")
    print(f"  已复制 {result.images_copied} 张图片")
```

### 低层接口

```python
from parallel_text_viewer import SingleFileGenerator, BookIndexGenerator

# 生成单章 HTML
gen = SingleFileGenerator(
    main_file="data/chapter_cn.md",
    side_file="data/chapter_en.md",
    title="Chapter 1",
)
gen.generate("output/chapter.html")

# 从配置文件生成完整书籍
gen = BookIndexGenerator(config_file="output/config.json")
gen.generate(output_dir="output/")
```

---

## 项目结构

```
parallel_text_viewer/
├── __init__.py              # 公开 API
├── __main__.py              # CLI 入口
├── cli.py                   # 参数解析与命令分发
├── core.py                  # 数据模型、配置、文本处理、构建 API
├── generators.py            # HTML 生成器（单文件、书籍索引、书页）
├── renderer.py              # 模板渲染引擎
├── utils.py                 # 文件/图片/路径工具函数
└── html_templates/          # 前端模板（CSS、JS、HTML）
    ├── chapter.html / .css / .js
    ├── index.html / .css / .js
    ├── book_page.html / .css
    ├── common.css / common.js
    └── state_manager.js
```

---

## 部署

### 构建并部署到服务器

```bash
# 打包所有作品为 deploy.tar.gz
python scripts/deploy.py

# 打包并推送到远程服务器
python scripts/deploy.py --push
```

详细部署方案见 [`docs/DEPLOY.md`](docs/DEPLOY.md)。

---

## 许可

MIT License © 2025 Elysia

book = factory.create_book_index_generator(
config_file="config.json"
)

````

## 配置文件（Config v2.0）

自动生成的 `config.json` 示例：

```json
{
  "meta": {
    "book_id": "2930",
    "title": "示例书名",
    "images": {
      "base_path": "images",
      "strategy": "directory"
    }
  },
  "works": [
    {
      "work_id": "work_1",
      "volumes": [
        {
          "volume_id": "vol_001",
          "chapters": [
            {
              "chapter_id": "118227",
              "title": "第1话",
              "main_text": "data/chapters/2930/vol_001/cn/118227.md",
              "side_text": "data/chapters/2930/vol_001/en/118227.md",
              "images": {
                "files": {}
              }
            }
          ]
        }
      ]
    }
  ]
}
````

## 输出说明

```
output/
├── index.html               # 书籍索引主页
├── config.json              # 使用的配置文件
├── volumes/
│   └── vol_001/
│       ├── chapter_1.html   # 章节页面（双语对比）
│       └── ...
└── images/
    └── 2930/
        └── vol_001/
            └── *.jpg        # 自动复制的图片
```

打开 `index.html` 查看完整的书籍索引和导航。

## 核心 API

### 文本处理

```python
from parallel_text_viewer.core import parse_lines, parse_md_lines, validate_line_counts

# 读取纯文本行
lines = parse_lines(Path("file.txt"))

# 读取 Markdown 并提取标题
title, lines = parse_md_lines(Path("file.md"))

# 验证和对齐行数
main_lines, side_lines = validate_line_counts(
    main_lines, side_lines,
    main_identifier="cn",
    side_identifier="en"
)
```

### 生成器

```python
from parallel_text_viewer import SingleFileGenerator, BookIndexGenerator

# 单文件
gen = SingleFileGenerator(
    main_file=Path("main.md"),
    side_file=Path("side.md"),
    title="Title",
    primary="a",              # 主文本为 a 或 b
    orientation="vertical",   # 垂直或水平
    sync=False,               # 是否同步滚动
)
gen.generate(output_dir=Path("output"))

# 书籍
gen = BookIndexGenerator(config_file=Path("config.json"))
gen.generate(output_dir=Path("output"))
```

## 常见问题

**Q: 图片为什么不显示？**

A: 确保：

- 图片文件在 `data/images/` 或对应卷的 `images/` 目录
- `output/images/` 包含图片副本
- 检查浏览器控制台查看 404 错误

**Q: 中英文行数不对齐怎么办？**

A: 生成器会自动用空行填充较短的文本。可在 HTML 中手动编辑行对应关系。

**Q: 能否自定义样式？**

A: 修改 `parallel_text_viewer/html_templates/` 中的模板文件，重新生成 HTML 即可应用新样式。

**Q: 支持哪些格式？**

A:

- 输入：`.md`（Markdown）、`.txt`（纯文本）
- 图片：`.jpg`、`.png`、`.gif` 等常见格式

## 技术细节

- **语言**：Python 3.7+
- **依赖**：仅使用标准库（pathlib、json、re、logging、abc、dataclasses）
- **模板**：内置 HTML 生成（无 Jinja2 等依赖）

## 许可证

MIT License © 2025 Elysia - 详见 [LICENSE](LICENSE)

## 更新日志

### v0.7.0 (2026-05-04)

- ✅ 架构扁平化：6 个子包合并为 6 个顶层模块
- ✅ 删除 600+ 行过时代码和遗留文档
- ✅ 35 个测试全部通过
- ✅ 保留完整的 API 兼容性

### v0.6.0 (2025-12-04)

- ✅ 首个稳定发布版本
- ✅ Config v2.0 配置格式
- ✅ 改进的图片路径处理（仅保留文件名）
- ✅ 完整行对齐和填充
- ✅ 支持 CLI 和 Python API
- ✅ 安全的项目清理（构建产物归档）
