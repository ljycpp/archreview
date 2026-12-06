# 屋顶光伏读数复核

模拟读取同一时点的光伏功率包。主源不可用时允许使用同批次镜像并标记来源。双源失败需要明确报告。只累计 ok 状态。Java 服务调用方需要分别观察 stale 与 check 的拒收数，用于校验过滤行为。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/MeterAudit.java src/sample/MeterSource.java src/sample/PowerReading.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main live 120:ok 100:stale 80:check
```
