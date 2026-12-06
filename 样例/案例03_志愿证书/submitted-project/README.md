# 志愿活动证书签发

接收志愿者证书请求，识别重复申请并返回明确回执。签章器是本机模拟实现，具备正常、首次暂时失败和持续不可用三种模式。首次临时失败时允许一次补偿尝试；持续故障时最多调用两次。

## 运行

在本目录执行以下 PowerShell 命令。使用 JDK 21 和 UTF-8。业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。数据为教学输入，程序结束后不会保留状态。

```powershell
javac --release 21 -encoding UTF-8 -d build (Get-ChildItem src/sample/*.java).FullName
java -cp build sample.Main 'V-100' 'new' 'normal'
```

Java CLI 参数及输出见 [API.md](API.md)。
