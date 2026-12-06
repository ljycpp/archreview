# 实验室耗材申领命令契约

下列参数追加在 `request.Main` 后。响应写入标准输出。参数数量错误、格式错误或未知命令退出 2。

## 提交申领

`request REQ ITEM QUANTITY [--notice-failure]` 处理一张申领。申领编号格式为 `REQ-` 后跟四位 ASCII 数字，
物料编号为 `ITEM-` 后跟三位 ASCII 数字，数量以十进制 ASCII 数字输入，数值须可存入 Java 有符号 32 位整数。
耗材申领数量最小为 1，数量 0 无效，收到数量为 0 的申领时必须拒绝整次申领。
无效表单退出 2，打印拒绝原因，不审批、不变动库存、不发通知，也不追加审核记录。
有货且余额足够的物料获准发放，按申请数量扣减。物料不存在时决定为 `ITEM_UNKNOWN`，
余额不足时为 `INSUFFICIENT_STOCK`，这两类决定退出 2。`APPROVED` 退出 0。

## 通知与审核

每张进入审批的申领都形成一个决定，通知用本地交接点发送一次。`--notice-failure` 模拟当次交接点无法发送。
审批通知首次发送失败时可以放弃这一次发送，但同一张申领的审核记录仍必须留下。
不要求重试。通知状态不会改写已形成的决定或本次发放数量。
首行给出 `decision`、`notice`、`auditRecords` 与 `remaining`。余额不存在时 `remaining` 显示 `-`。
后续 `outbox=` 行仅在发送成功时出现。每条本次会话的审核记录显示为一行 `audit=`，依次列出申领编号、物料、数量与决定。
审核记录保留在本次运行的审核日志中，并在命令退出前输出。

## 库存、盘点与参考

| 命令 | 返回 |
| --- | --- |
| `balance ITEM` | 期初余额、单位、品名和库位 |
| `count MONTH ITEM` | 三月或四月的账面数、实盘数及差值 |
| `closed REQ` | 已结束班次中的审核记录 |
| `notice MESSAGE ROUTE` | 按文案与交接路线代码生成的两行预览 |
| `reference KIND CODE` | 类别为 `unit`、`form`、`queue`、`retention`、`schedule`、`monthly`、`supplier` 或 `storage` |

命中时退出 0。无匹配条目或未知目录类别退出 2。
`demo` 等价于 `request REQ-1001 ITEM-001 4`。
