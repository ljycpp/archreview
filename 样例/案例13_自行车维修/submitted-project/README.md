# 自行车维修工单安排

维修点按输入顺序安排同一班次的工单。补胎用 15 分钟，刹车保养用 25 分钟，放不下时列为候补并继续。每个编号只认可第一次提交。零预算合法。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/Ticket.java src/sample/Workshop.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main 40 A:tire B:brake
```
