# CLI 契约

`java -cp build sample.Main <dry|mild> <湿度整数>`

PLAN mode=... liters=N。湿度范围为 0 到 100。日期使用运行环境所在时区。

成功的业务响应写 UTF-8 标准输出，退出码为 0。命令行输入不符合契约时退出 2，使用标准错误。可区分的业务状态与输入错误依各场景定义。
