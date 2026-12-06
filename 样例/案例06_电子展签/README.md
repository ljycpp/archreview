# 案例 06 电子展签内容生成

接收展品名称列表并生成展签预览。缓存凭据来自同一命令上一轮输出，可回传复用；无凭据时传入 -。凭据损坏时重新生成。最多 128 个展品，名称为 1 至 30 个汉字、字母、数字或短横线。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例06_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
