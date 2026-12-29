# 开发规范

用 Go 写的个人 cloud agent。人和 AI 都按这份规范来。

- 产品和进度：[reference/README.md](reference/README.md)
- 计划和验收：[reference/plan.md](reference/plan.md)
- 设计和决策：[reference/design.md](reference/design.md)
- 学习方式：[reference/learning.md](reference/learning.md)

## AI 助手先读这里

这是一个**学习项目，实现代码由作者自己写**。

- 不要写实现代码，也不要直接改 `cmd/`、`internal/` 里的文件，除非作者明确说“给答案”或“你来改”。
- 可以做：讲概念、出任务单、给分级提示、运行和测试、弄坏它、逐行 review、改 `reference/` 里的文档。
- 指出问题时说清位置、后果和方向，不附上改好的代码。
- 没有要求就不提交、不推送。
- 说“通过”之前必须真的跑过，并贴出命令和结果。

## 目录

```
cmd/agent/        命令行入口（阶段 1）
cmd/agentd/       agent 服务（阶段 2 起）
cmd/sandboxd/     沙箱服务（阶段 2 起）
internal/         业务代码，按职责分包
docs/             每一步的设计记录，作者自己写
reference/        计划、设计、资料、学习规范
learn/            任务单和学习日志，不进 git
```

- `main.go` 只做读配置、组装、启动，逻辑放 `internal/`。
- 先写在一个包里，第 7 步再拆。不提前建空目录和空接口。
- 包名用一个小写单词，说明它管什么；不用 `util`、`common`。

## Go 代码

**错误**
- 不忽略错误。确实不用管的，写 `_ =` 并注明原因。
- 往上返回时加上在做什么：`fmt.Errorf("启动容器 %s: %w", id, err)`。
- 判断错误用 `errors.Is` / `errors.As`，不比较字符串。
- 一个错误只处理一次：要么记日志，要么返回，不两样都做。
- 除了启动阶段，不用 `panic` 和 `log.Fatal`。

**context**
- 会阻塞的函数，第一个参数是 `ctx context.Context`。
- 不把 `ctx` 存进结构体。
- 主流程被取消后仍要做的清理（如删容器），用一个新的、带超时的 `ctx`。

**并发**
- 启动 goroutine 之前先想清楚：谁让它停，谁等它结束。
- 由发送方关闭 channel。
- 队列和缓冲都有上限，满了怎么办要写明。
- 持有锁的时候不做网络请求、不调 Docker、不查数据库。

**结构**
- 不用可变的全局变量，会话状态放进 `Session`，依赖从构造函数传进来。
- 接口由使用方定义，只包含用到的方法；有第二个实现（包括测试用的假实现）时才抽。
- 打开的东西当场 `defer` 关闭：响应体、文件、行集、容器。

**日志**
- 用标准库 `log/slog`，带上 `session_id`、`sandbox_id` 这类字段。
- 不记录 API Key，也不记录完整的模型请求。

## 安全底线

仓库是公开的，下面几条没有例外：

- 密钥只从环境变量读。`.env` 不进 git，仓库里只放写着占位值的 `.env.example`。
- API Key 不传进沙箱，包括环境变量、文件和命令行参数。
- 不把 `docker.sock` 和宿主机目录挂进沙箱。
- 沙箱必须有内存、CPU、进程数和时间上限，用非 root 用户运行。
- 模型给的路径一律当作不可信：先规范化，再确认还在 `/workspace` 里。
- 拼 SQL 一律用参数占位符。

## 数据库（阶段 2 起）

- 改状态用带条件的 `UPDATE ... WHERE state = ?`，并检查影响行数。
- 要一起成功的写入放进同一个事务，事务里不调模型和 Docker。
- 表结构只通过迁移文件改，已经提交的迁移不再修改。

## 测试

- 单元测试不联网、不需要 Docker 和真实 Key，用假模型、假沙箱。
- 需要 Docker 或数据库的测试放在 `//go:build integration` 后面。
- 多种输入的逻辑用表格测试。
- 不用 `time.Sleep` 等结果，用 channel 或带超时的 `ctx`。
- 修 bug 先写一个会失败的测试。

提交前跑一遍：

```sh
gofmt -l .                 # 应该没有输出
go vet ./...
go test -race ./...
go test -race -tags=integration ./...   # 改了沙箱或数据库时
```

## 依赖

默认用标准库。要加新依赖，先在 `reference/design.md` 的决策表里写一行理由。哪些自己写、哪些用库，见 `reference/plan.md`。

## 提交

- 一次提交只做一件事，提交时代码能编译、测试能过。
- 标题写做了什么，前面带上步骤：`步 4：bash 工具在容器里执行`。
- 提交前看一遍 `git diff`，确认没有密钥和调试输出。

## 一步算完成

- [ ] `plan.md` 里这一步的内容做完，阶段最后一步还要过全部验收项
- [ ] 上面的检查命令全部通过
- [ ] review 里的“必须改”都改完
- [ ] `docs/` 里有这一步的设计记录
- [ ] 能不看代码讲清楚
