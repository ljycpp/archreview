# CLI 契约

`java -cp build sample.Main <编号:到达:预热:烘焙,...>`

逐行输出 JOB 和 start、bakeStart、end、preheat。其中 preheat 是预热时长。末行 idleSteps 是推进空闲时钟的操作次数。

成功的业务响应写 UTF-8 标准输出，退出码为 0。命令行输入不符合契约时退出 2，使用标准错误。可区分的业务状态与输入错误依各场景定义。
