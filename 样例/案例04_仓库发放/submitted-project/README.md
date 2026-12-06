# 公益仓库物资发放核验

在内存模拟一组连续出库。成员可处理本人的申请，仓管员可协助处理。每次从现有库存扣减，不足时保留库存。每笔数量须大于零，不合法输入在执行前统一拒绝。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'M1' 'M1' 'member' '12' '3,5,9'
```

Java CLI 参数及输出见 [API.md](API.md)。
