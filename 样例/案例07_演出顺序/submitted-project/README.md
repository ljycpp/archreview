# 社团演出出场安排

评分更高的队伍优先演出，同分队伍用抽签决定次序。出场编号从 1 开始。优先级为 0 到 100，共 1 到 40 支队伍。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main '弦乐:8,舞团:9,合唱:7'
```

Java CLI 参数及输出见 [API.md](API.md)。
