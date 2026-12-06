# 校园器材借用命令契约

参数追加在 `access.Main` 后。响应写入标准输出。子命令或参数数量错误时打印用法并退出 2。

## 借用与回执

`checkout ASSET GROUP DAYS` 接受精确的设备编号，`GROUP` 为 `class`、`club` 或 `staff`。
`DAYS` 由 ASCII 数字组成，数值范围为 1 至 9。类别或天数无效时，输出具体原因并退出 2。
表单有效后，未知设备、正在维护、仅限员工以及超过设备天数上限分别给出 `UNKNOWN_ASSET`、
`IN_MAINTENANCE`、`STAFF_ONLY` 和 `INVALID_TERM`。检查按所列顺序执行。
`STAFF` 设备仅提供给 `staff`，`GENERAL` 设备可提供给三种类别。
柜台受理结果输出两联，每联单独成行，顺序为 `DESK`、`BORROWER`。
两联都必须完整打印设备编号、申请天数和相同的状态文字，供双方分别留存。
`CHECKED_OUT` 退出 0，业务拒绝的状态退出 2。每次命令在新的柜台会话运行。

## 开放时段

`hours SESSION` 首先打印时段编号、服务柜台和日期，然后按分钟输出 `HH:mm OPEN`。
每个开放分钟必须输出一行，包含起始分钟，不包含结束分钟。时段在同一日且持续 1 至 120 分钟。
拟查时段不存在时打印 `未找到服务时段` 并退出 2。

## 资料

| 命令 | 返回 |
| --- | --- |
| `equipment ASSET` | 设备编号、名称、服务柜台、天数上限、使用范围和状态 |
| `handoff KIT HANDLING` | 先输出套件清点事项，再输出搬运事项，两个代码均须有效 |
| `reference KIND CODE` | 类别为 `campus`、`program`、`shelf`、`care`、`rules`、`return`、`label`、`review` 或 `calendar` |

查阅命中退出 0，类别不受支持或代码未命中退出 2。
`demo` 等价于 `checkout EQ-001 class 3`。
