# 徒步路线海拔窗口预览

给每个完整连续窗口报告最高海拔，用于预览徒步路线的局部峰值。人工序列允许重复和零下海拔。窗口宽度可随路线点数增长。输入样本访问次数应与路线点数成线性关系。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/ElevationInput.java src/sample/Main.java src/sample/RollingPeak.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main manual 3 4 7 7 2 1
```
