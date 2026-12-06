# 案例 08 蓄水池水位巡检批处理

逐笔检查模型水池的液位百分比。0 到 100 有效，80 起标记关注，较低值标记正常。任一项格式或范围有误时仍继续核对其他记录，并指出该项的原始序号。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例08_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
