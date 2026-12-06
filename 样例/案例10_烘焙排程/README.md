# 案例 10 单炉烘焙工序排程

模拟一台烤炉，先到先服务。同分钟到达按输入顺序。每单有自己的预热和烘焙用时。到达分钟为 0 到 100000，预热和烘焙各 1 到 120 分钟，最多 128 单。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例10_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
