# CLI 契约

`java -cp build sample.Main <领用者编号> <负责人编号> <member|steward> <库存> <申请数,申请数,...>`

逐行输出 GRANTED 或 INSUFFICIENT 与 requested、stock 字段。授权不足输出 FORBIDDEN 并保持库存。库存和单笔申请数的上限均为 10000。

成功的业务响应写 UTF-8 标准输出，退出码为 0。命令行输入不符合契约时退出 2，使用标准错误。可区分的业务状态与输入错误依各场景定义。
