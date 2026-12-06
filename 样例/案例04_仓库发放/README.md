# 案例 04 公益仓库物资发放核验

在内存模拟一组连续出库。成员可处理本人的申请，仓管员可协助处理。每次从现有库存扣减，不足时保留库存。每笔数量须大于零，不合法输入在执行前统一拒绝。

0 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例04_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
