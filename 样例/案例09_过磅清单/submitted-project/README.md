# 包裹过磅记录汇总

以包裹编号去重，保留第一次过磅读数。读数须为 1 到 50000 克。每次最多 512 条。记录作为模拟计重数据，不写库存或设备。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'A:400,B:150,A:400'
```

Java CLI 参数及输出见 [API.md](API.md)。
