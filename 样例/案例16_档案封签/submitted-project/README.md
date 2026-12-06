# 档案封签交接台

离线演示工具提供封签预览回执及批次类别汇总。已登记封签的预览决策都要附一条仅包含演示编号和终态的审计事件，便于核对交接。尚未登记的编号不生成封签事件。汇总同时给出数字封签和纸质封签数量，在单次业务记录扫描内完成。

本项目使用 JDK 21 标准库和 UTF-8，数据均为合成数据。无网络、生产账号、外部数据库或持久化要求。

## 运行

在项目根目录执行以下命令。

```powershell
javac --release 21 -encoding UTF-8 -d out src/sample/Main.java src/sample/PreviewDesk.java src/sample/SealBook.java src/sample/SealSummary.java
java '-Dfile.encoding=UTF-8' '-Dstdout.encoding=UTF-8' '-Dstderr.encoding=UTF-8' -cp out sample.Main preview D1
```
