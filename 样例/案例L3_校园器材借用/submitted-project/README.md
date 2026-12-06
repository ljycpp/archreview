# 校园器材借用

这个命令行程序供校园器材柜台演示借用受理、器材检查、开放时段查询和交接清单。借用类别体现课程、社团或教职工的使用范围。设备状态、开放时段和参考资料随应用提供。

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
java "-Dstdout.encoding=UTF-8" -cp out access.Main
java "-Dstdout.encoding=UTF-8" -cp out access.Main help
```

## 常用操作

| 操作 | 在启动命令后追加 |
| --- | --- |
| 为课程借用一套三脚架三天 | `checkout EQ-001 class 3` |
| 查询器材所在柜台、状态和天数上限 | `equipment EQ-001` |
| 查看某次值班的逐分钟时间表 | `hours SES-001` |
| 输出套件清点及搬运事项 | `handoff KIT-001 SAFE-001` |
| 查询借还柜台指引 | `reference return RET-001` |
| 查询对应回执的归档标签 | `reference label LBL-001` |

值班演练每次在一个独立进程开始，终端会同时显示柜台联和借用人联。
`equipment` 查询内置器材台账，`hours` 查询内置值班表，两类查询可以独立运行。
编号和类别区分大小写。
