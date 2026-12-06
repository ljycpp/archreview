# 图书移库批次登记

库管员可以同时向不同书区调拨图书。冷库暂停接收，调拨应延期，其他书区指令应继续并给出各自终态。台账包供其他工具复用，架构约束为台账包不依赖调拨流程包。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/catalog/SectionLedger.java src/sample/transfer/MoveOrder.java src/sample/transfer/Relocator.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main A1:open B2:cold C3:reserve
```
