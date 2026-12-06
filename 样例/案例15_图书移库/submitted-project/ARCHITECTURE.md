# 当前模块及依赖

- sample 是 CLI，依赖 sample.transfer 和 sample.catalog。
- sample.transfer 维护指令与批次编排，调用 SectionLedger 登记单项调拨。
- sample.catalog 持有图书位置台账，登记方法接收 MoveOrder。
