# 案例 01 社区影厅座位推荐

只推荐一个空闲座位。A 排优先靠近中间，B 排优先靠近入口端，距离相同时选择小号座位。位图 1 表示可选、0 表示已占，最多 512 位。未知排号是输入错误，合法排座位已满时返回 EMPTY。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例01_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
