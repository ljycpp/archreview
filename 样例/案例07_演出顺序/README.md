# 案例 07 社团演出出场安排

评分更高的队伍优先演出，同分队伍用抽签决定次序。出场编号从 1 开始。优先级为 0 到 100，共 1 到 40 支队伍。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例07_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
