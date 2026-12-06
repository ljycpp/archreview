# CLI 与 Java 接口

CLI 输入：读取模式 功率:状态 ...。模式 live 表示主源可用，mirror 表示仅镜像可用，unavailable 表示双源不可用。状态 ok、stale、check，功率 0 到 12000。输出接收数、拒收总数、功率和来源。Java 层 Report 应暴露两类拒收计数。输入错误退出 2，双源失败退出 3。
