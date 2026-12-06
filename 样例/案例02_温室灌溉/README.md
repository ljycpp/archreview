# 案例 02 温室灌溉计划

按当前日期和温室模式制订灌溉计划。dry 的湿度最低阈值是 40，mild 是 30。达到阈值不灌溉；低于阈值时，工作日灌溉 12 升，周末灌溉 8 升。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例02_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
