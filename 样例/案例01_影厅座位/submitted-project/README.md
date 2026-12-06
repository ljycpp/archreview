# 社区影厅座位推荐

只推荐一个空闲座位。A 排优先靠近中间，B 排优先靠近入口端，距离相同时选择小号座位。位图 1 表示可选、0 表示已占，最多 512 位。未知排号是输入错误，合法排座位已满时返回 EMPTY。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'A' '11101'
```

Java CLI 参数及输出见 [API.md](API.md)。
