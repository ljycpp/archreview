# 电子展签内容生成

接收展品名称列表并生成展签预览。缓存凭据来自同一命令上一轮输出，可回传复用；无凭据时传入 -。凭据损坏时重新生成。最多 128 个展品，名称为 1 至 30 个汉字、字母、数字或短横线。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main '铜钟|陶碗' '-'
```

Java CLI 参数及输出见 [API.md](API.md)。
