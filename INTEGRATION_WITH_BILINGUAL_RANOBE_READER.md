# 与 BilingualRanobeReader 集成

BilingualRanobeReader 以 raw Markdown 和 Dualign `report.json` 为权威数据。构建阅读器时执行：

1. 验证报告格式、正文哈希和对齐关系；
2. 在系统临时目录创建 `vol_NNN/paired/*.{source,target}.md`；
3. 调用 `build_from_data()`，将临时目录作为 `working_dir`，真实 `data/` 作为 `asset_data_root`；
4. 完成构建后自动删除临时目录。

因此阅读器不会读取 raw 中尚未重放的错位文本，管理器也无需长期维护派生 Markdown。Catalog、封面和插图仍直接来自真实素材目录。
