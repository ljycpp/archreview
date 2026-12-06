# 共享工位预约预检

访客单次最多 30 分钟，会员 60 分钟。回执同时显示适用上限。占用区间左闭右开。调整某类时长时，判定与显示应一致。验收使用自选占用表核对相接、重叠和超长三个边界。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/BookingDesk.java src/sample/Interval.java src/sample/Main.java src/sample/ReceiptGuide.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main guest 570 600
```
