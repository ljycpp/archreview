# 实验室耗材申领

这个程序在共享实验室的值班桌上演示耗材申领、发放决定、交接通知和盘点核对。每次运行申领命令都开启一个新会话，使用内置盘点材料和期初库存。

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
java "-Dstdout.encoding=UTF-8" -cp out request.Main
java "-Dstdout.encoding=UTF-8" -cp out request.Main help
```

## 常用操作

| 操作 | 在启动命令后追加 |
| --- | --- |
| 从共享库领取四箱过滤片 | `request REQ-1001 ITEM-001 4` |
| 查看库位与期初余额 | `balance ITEM-001` |
| 查看四月某物料的盘点差异 | `count 4 ITEM-001` |
| 查看已经结束的班次记录 | `closed REQ-2001` |
| 结合文案和交接路线预览通知 | `notice MSG-001 RTE-001` |
| 查阅盘点时使用的月报索引 | `reference monthly MON-001` |

在交接演练中可对 `request` 增加 `--notice-failure`，模拟通知交接点本次不可用。
终端依次打印决定、通知状态和本会话的审核记录，便于值班员核对。
期初查询和历史盘点是独立视图，重复启动程序可用同一批数据复盘。
