# 当前模块及依赖

- Main 将 CLI 入参转换成 PowerReading 和 MeterSource，打印统计回执。
- MeterSource 表达同批次主源和镜像，模式决定源是否可用。
- MeterAudit 负责来源选择和分类统计，依赖 MeterSource 与 PowerReading。
