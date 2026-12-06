# 温室灌溉计划

按当前日期和温室模式制订灌溉计划。dry 的湿度最低阈值是 40，mild 是 30。达到阈值不灌溉；低于阈值时，工作日灌溉 12 升，周末灌溉 8 升。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'dry' '99'
```

Java CLI 参数及输出见 [API.md](API.md)。
