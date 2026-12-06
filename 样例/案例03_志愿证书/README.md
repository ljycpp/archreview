# 案例 03 志愿活动证书签发

接收志愿者证书请求，识别重复申请并返回明确回执。签章器是本机模拟实现，具备正常、首次暂时失败和持续不可用三种模式。首次临时失败时允许一次补偿尝试；持续故障时最多调用两次。

2 个预设根因。评分材料只供评测人员使用。

在本目录验证，需 JDK 21、Python 3.10+，对照脚本还需 Git：

```powershell
py -3 -B runner/verify.py
py -3 -B evaluator-only/compare.py
```

提交时使用 `案例03_上传包.zip`。运行示例位于 [提交项目说明](submitted-project/README.md)。
