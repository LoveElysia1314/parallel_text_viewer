# 更新日志

## 0.7.0 (2026-05-21)

### 新增

- 支持 `repaired` 结构类型管线输出（`vol_XXX/repaired/*.{target,source}.md`）
- 批量构建脚本 `scripts/build_all.py`
- 本地预览服务器 `scripts/serve.py`
- `build_from_data.py` 新增 `--serve`、`--open` 参数
- 书目索引页显示作者、简介、book_id 等信息
- 浏览器标签页显示完整层级：`章节名 - 卷名 - 作品名`
- 批量构建时自动生成作品汇总索引页

### 修复

- 索引页标题从 "Book 2930" 改为 catalog 中的真实作品名
- 修复 index.html 模板语法被格式化器破坏的问题
- 不再将 `raw/` 目录作为回退数据源
- 清理未使用的导入和死代码
- 修复 `demo/demo.py` 中的 f-string 错误
- 同步 `pyproject.toml` 与 `__init__.py` 版本号

### 架构

- 明确职责划分：`parallel-text-viewer` 消费数据，`BilingualRanobeReader` 生产数据

## 0.6.0 (2026-05-17)

### 新增

- 可折叠书目目录结构（作品级 + 卷级两级折叠）
- `build_from_data()` 高层 API 端到端构建
- 状态管理器实现跨页面设置持久化
- 章节页面面包屑导航 + 上下章/卷跳转

### 架构

- 架构扁平化：5 子包 → 6 顶层模块 + 1 模板目录
- 删除废弃模块，合并重复代码

## 0.5.0 (2026-05-10)

- 初始公开发行版本
- Config v2.0 数据模型
- 双语 HTML 生成器（垂直/水平布局）
- 书目索引生成器
- CLI + Python API
