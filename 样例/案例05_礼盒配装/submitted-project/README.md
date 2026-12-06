# 礼盒配装方案计数

使用长度为 1 或 2 的隔板模组填满一条礼盒槽位。不同模组顺序视为不同方案。零格允许一个空方案。当前模拟的槽位数为 0 到 20。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main '5'
```

Java CLI 参数及输出见 [API.md](API.md)。
