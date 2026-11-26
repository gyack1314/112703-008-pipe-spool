# 转换程序的输出管道

目录中的现场会话全部使用合成记录。实际内核行为由本机同用户的临时进程、文件或连接提供。

## 现场数据

程序 stdout 帧为 4 字节网络序无符号长度和其后的原始字节。stderr 是独立诊断字节流，进程退出码由 Linux 进程状态提供。会话描述每个来源独立写入的动作。

`field-session.json` 中的 actions 带相对时点与原始操作名。同一时点的动作可能相遇，记录顺序用于重放输入。现场观测和业务请求均保留原始内容。

## 运行

使用 Linux 上的 Python 3.11 和标准库。运行 `python -m unittest discover -s tests -v` 检查会话和内核接口。运行 `python field_peer.py --probe` 可单独查看原始操作的观察值。临时进程和文件只在指定的联调范围中使用。

设备入口 `python field_peer.py device 来源名`。对记录中设有 barrier_after 的来源，加 wait 可使设备在该分段后等待标准输入的一行。帧内容为 byte 字段指定字节的重复，chunks 列出分段长度。总长度小于头部声明的记录模拟提前退出。
