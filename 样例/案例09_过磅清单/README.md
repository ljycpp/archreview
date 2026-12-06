# 案例 09 包裹过磅记录汇总

以包裹编号去重，保留第一次过磅读数。读数须为 1 到 50000 克。每次最多 512 条。记录作为模拟计重数据，不写库存或设备。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例09_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
