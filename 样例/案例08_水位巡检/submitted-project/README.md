# 蓄水池水位巡检批处理

逐笔检查模型水池的液位百分比。0 到 100 有效，80 起标记关注，较低值标记正常。任一项格式或范围有误时仍继续核对其他记录，并指出该项的原始序号。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'N1:50,N2:90'
```

Java CLI 参数及输出见 [API.md](API.md)。
