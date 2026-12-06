# 社区图书漂流

这个命令行程序面向社区图书漂流点的值班员，提供副本查询、预约受理、借阅批次汇总和柜台参考目录。内置数据包含不同社区的取书点，借阅历史覆盖多个时段，柜台参考条目可以用公开显示的代码直接查阅。

## 编译

在项目根目录运行下面两行。Windows 使用 PowerShell。

```powershell
$sources = (Get-ChildItem -Path src -Recurse -Filter '*.java').FullName
javac --release 21 -encoding UTF-8 -d out $sources
```

Linux 和 macOS 可以用下面的命令编译。源码路径中不含空格。

```sh
find src -name '*.java' -print > sources.txt
javac --release 21 -encoding UTF-8 -d out @sources.txt
```

## 运行

在 UTF-8 终端运行。退出码在 PowerShell 中可用 `$LASTEXITCODE` 查看，在 POSIX shell 中可用 `echo $?` 查看。
不带参数时运行内置演示。目录数据随源码分发，运行不需要初始化文件或外部服务。

```text
java "-Dstdout.encoding=UTF-8" -cp out intake.Main
java "-Dstdout.encoding=UTF-8" -cp out intake.Main help
```

## 常用操作

| 操作 | 在启动命令后追加 |
| --- | --- |
| 受理一个可借副本的预约 | `hold BK-0001` |
| 汇总批次并显示逐读者明细 | `loan-report 16 --rows` |
| 查看指定副本 | `catalog BK-0001` |
| 查看一个书架标签 | `browse shelf SHF-001` |
| 查看取书时段 | `desk window WIN-001` |
| 查看开放时间 | `branch hours HRS-001` |
| 预览柜台通知 | `notice TXT-001 DLV-001` |
| 查阅借阅归档指引 | `loans archive ARC-001` |

`loan-report` 的数值参数决定批次使用多少条历史借阅记录。省略 `--rows` 时，只展示批次统计。
副本编号、参考目录代码和子命令区分大小写。
每次启动都重新加载所需数据，适合本地值班演示和操作交接。
