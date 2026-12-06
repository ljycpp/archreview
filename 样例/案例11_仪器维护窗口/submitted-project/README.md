# 实验室仪器维护窗口查询

值班员查询 scope、scale 或 mixer 的可预约维护时间。实时目录离线时，若有最近发布的窗口则显示并标记来源，供核对。无快照时提示暂不可用。仪器编号输错时列出有效编号。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/Planner.java src/sample/WindowSource.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main scope normal
```
