# 植物园导览字幕查询

园区员工用语言代码和点位查看导览字幕，语言代码不区分大小写。某个已支持语言缺一条翻译时，展示中文并提示缺哪种翻译。加入新语言的字幕材料后，查询和可用语言清单应同步更新。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/CaptionBook.java src/sample/Guide.java src/sample/LocaleMenu.java src/sample/Main.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main en gate
```
