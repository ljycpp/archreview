# 园区班车可达性汇总

查询两个站点间最少乘车段数，或汇总出发站可达站点数（含起点）及最短段数之和。走廊含 n−1 个依次连通的单向站点和 1 个合法孤立站。汇总边访问量应随线路规模线性增长。未知编号属于输入错误，合法孤立站属于无路线。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/ShuttleNetwork.java src/sample/TripPlanner.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main 16 0
```
