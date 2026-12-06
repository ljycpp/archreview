# CLI 契约

`java -cp build sample.Main <编号> <new|existing> <normal|temporary|offline>`

输出 ISSUED、ALREADY_ISSUED 或 UNAVAILABLE，附编号及 calls 字段。calls 是本次实际签章调用次数。重复申请不调用签章器。

成功的业务响应写 UTF-8 标准输出，退出码为 0。命令行输入不符合契约时退出 2，使用标准错误。可区分的业务状态与输入错误依各场景定义。
