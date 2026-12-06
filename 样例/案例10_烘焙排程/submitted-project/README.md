# 单炉烘焙工序排程

模拟一台烤炉，先到先服务。同分钟到达按输入顺序。每单有自己的预热和烘焙用时。到达分钟为 0 到 100000，预热和烘焙各 1 到 120 分钟，最多 128 单。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'C1:3:2:4,C2:4:1:2,C3:30:4:4'
```

Java CLI 参数及输出见 [API.md](API.md)。
