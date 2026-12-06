# CLI 契约

`java -cp build sample.Main <排号 A|B> <座位位图>`

FOUND seat=N comparisons=M 返回推荐座位及推荐策略执行的候选对比较次数。EMPTY comparisons=0 表示没有候选。座位从 1 编号。

成功的业务响应写 UTF-8 标准输出，退出码为 0。命令行输入不符合契约时退出 2，使用标准错误。可区分的业务状态与输入错误依各场景定义。
