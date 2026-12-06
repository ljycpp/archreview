# 自习室通风建议仿真

离线仿真只给建议，不操作设备。quiet 档在达到 1000 时打开，降至 800 时关闭。active 档的阈值为 1200 和 900。两阈值之间保持前一状态，避免频繁切换。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/RoomProfile.java src/sample/Ventilation.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main CLOSED quiet 1000 950 800
```
