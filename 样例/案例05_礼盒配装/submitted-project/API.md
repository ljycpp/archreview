# CLI 契约

`java -cp build sample.Main <可用格数>`

COUNT ways=N evaluations=M。evaluations 是为某个剩余长度评估方案数的次数，重复子问题分别计数。

成功的业务响应写 UTF-8 标准输出，退出码为 0。命令行输入不符合契约时退出 2，使用标准错误。可区分的业务状态与输入错误依各场景定义。
