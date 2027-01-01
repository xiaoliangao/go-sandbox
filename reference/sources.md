# 资料

**先自己写一版，再来读。** 读的时候只回答一个问题：它和我的写法差在哪，为什么。

源码链接固定在 2026-12-29 查看时的提交上，这样文件不会变。想看最新版，把链接里的提交号换成 `main`。

## 参考项目

| 项目 | 语言 | 许可证 | 我们学什么 |
|---|---|---|---|
| [Pi](https://github.com/earendil-works/pi) | TypeScript | MIT | 最小的 agent 循环和四个工具 |
| [Pi Durable](https://github.com/earendil-works/pi/tree/d5c6ac060b/packages/durable) | TypeScript | MIT | 每步落库、断点恢复、子会话 |
| [E2B runtime](https://github.com/e2b-dev/runtime) | Go | Apache-2.0 | 沙箱生命周期、回收、对账 |
| [pi-superagent](https://github.com/0x7067/pi-superagent) | TypeScript | MIT | 产品形态：常驻电脑、审批、定时任务 |

学思路、自己写。如果真要抄一段代码，保留原项目的许可证声明。

### 阶段 1：Pi

- [agent-loop.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/agent/src/agent-loop.ts)：只看 `runLoop`、`streamAssistantResponse`、`executeToolCalls` 三个函数。看它什么时候结束循环，工具出错时怎么告诉模型。
- [bash.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/src/tools/bash.ts)、[edit.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/src/tools/edit.ts)：看输出太长怎么截断，要改的文字找不到时怎么报错。

### 阶段 2：E2B（Go）

先读 [ARCHITECTURE.md](https://github.com/e2b-dev/runtime/blob/ea1b7d8f1a/docs/ARCHITECTURE.md) 的 System overview、Sandbox creation、Pause and resume 三节。文档很长，其余跳过。再按这个顺序看代码：

| 文件 | 对应我们的 |
|---|---|
| [cleanup.go](https://github.com/e2b-dev/runtime/blob/ea1b7d8f1a/packages/orchestrator/pkg/sandbox/cleanup.go) | 创建到一半失败时怎么收拾，从它开始读，比较短 |
| [keep_alive.go](https://github.com/e2b-dev/runtime/blob/ea1b7d8f1a/packages/api/internal/orchestrator/keep_alive.go) | 延长存活时间 |
| [evict.go](https://github.com/e2b-dev/runtime/blob/ea1b7d8f1a/packages/api/internal/orchestrator/evictor/evict.go) | 闲置回收器 |
| [cache.go](https://github.com/e2b-dev/runtime/blob/ea1b7d8f1a/packages/api/internal/orchestrator/cache.go) | 对账，看 `keepInSync` 和 `syncNodes` |
| [create_join.go](https://github.com/e2b-dev/runtime/blob/ea1b7d8f1a/packages/api/internal/orchestrator/create_join.go) | 多个请求同时启动一个沙箱，后到的怎么搭便车 |
| [envd 的 process 目录](https://github.com/e2b-dev/runtime/tree/ea1b7d8f1a/packages/envd/internal/services/process) | 沙箱里执行命令；我们先用 `docker exec` 代替 |

### 阶段 3：Pi Durable

先读 [README](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/README.md) 的 Concepts、Persist and Resume、Tools、Compaction、Abort and Subagents。完整规格有 7700 多行，不用读。再看这几个小例子：

| 例子 | 看什么 |
|---|---|
| [12-recovery.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/12-recovery.ts) | 关掉再打开，从停下的地方继续 |
| [19-inbox.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/19-inbox.ts) | 会话正忙时，新消息怎么排队 |
| [20-late-join.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/20-late-join.ts) | 客户端中途连上来 |
| [21-subagent-foreground.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/21-subagent-foreground.ts) | 前台子会话，重启后不重复派 |
| [22-subagent-background.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/22-subagent-background.ts) | 后台子会话 |
| [28-sandbox-per-conversation.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/28-sandbox-per-conversation.ts) | 一个会话对应一个沙箱 |
| [24-compaction.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/24-compaction.ts) | 长对话怎么总结旧消息 |

### 阶段 4：pi-superagent

- [PHILOSOPHY.md](https://github.com/0x7067/pi-superagent/blob/736cfdd6b8/PHILOSOPHY.md)：少打扰人，只在需要决定、做不下去、有结果时才说话。
- [architecture.md](https://github.com/0x7067/pi-superagent/blob/736cfdd6b8/docs/architecture.md)：看 The pieces、What survives an eviction、Approvals 三节。
- [memory.ts](https://github.com/0x7067/pi-superagent/blob/736cfdd6b8/src/memory.ts)：记忆怎么存、怎么放进提示词。
- [durability.md](https://github.com/0x7067/pi-superagent/blob/736cfdd6b8/docs/durability.md)：逐条列出每种工作崩溃后会怎样，可以照着给自己的项目写一份。
- [39-ask-a-person.ts](https://github.com/earendil-works/pi/blob/d5c6ac060b/packages/durable/test/examples/39-ask-a-person.ts)：等人审批时不占着进程。

## Go

| 资料 | 什么时候看 |
|---|---|
| [A Tour of Go](https://go.dev/tour/) | 第 1 步前过一遍基础语法，方法和接口到第 3 步再细看 |
| [Go by Example](https://gobyexample.com/) | 忘了怎么写时查 |
| [Effective Go](https://go.dev/doc/effective_go) | 第 5 步看错误处理 |
| [Context](https://go.dev/blog/context)、[Pipelines and cancellation](https://go.dev/blog/pipelines) | 第 4、6 步 |
| [Race Detector](https://go.dev/doc/articles/race_detector)、[模块布局](https://go.dev/doc/modules/layout) | 第 7 步 |
| [Code Review Comments](https://go.dev/wiki/CodeReviewComments) | 每次 review 前自查 |
| [标准库路由](https://go.dev/blog/routing-enhancements) | 阶段 2 写 HTTP 接口 |
| [访问数据库](https://go.dev/doc/database/) | 阶段 2 接 MySQL |
| [singleflight](https://pkg.go.dev/golang.org/x/sync/singleflight)、[semaphore](https://pkg.go.dev/golang.org/x/sync/semaphore)、[rate](https://pkg.go.dev/golang.org/x/time/rate) | 自己手写一版之后再看 |
| [pprof](https://go.dev/blog/pprof) | 阶段 5 |

## 大模型接口

- [Gemini 的 OpenAI 兼容接口](https://ai.google.dev/gemini-api/docs/openai)：第 1 步，看 REST 示例；第 3 步看 Function calling。
- [Gemini 思考签名](https://ai.google.dev/gemini-api/docs/thought-signatures?generate-content=true#openai)：第 3 步，调工具时必须原样带回。

## 阶段 6：能力扩展

- [MCP 官网](https://modelcontextprotocol.io)、[官方 Go SDK](https://github.com/modelcontextprotocol/go-sdk)
- [pi-superagent 的 skills.ts](https://github.com/0x7067/pi-superagent/blob/736cfdd6b8/src/skills.ts)：技能怎么存、怎么用。

## Docker

- Go 客户端用 [`github.com/moby/moby/client`](https://pkg.go.dev/github.com/moby/moby/client)（查看时最新是 v0.6.4）。很多教程用的 `github.com/docker/docker` 停在了 2025 年 11 月的 v28.5.2，两者接口可能对不上。
- [Engine API](https://docs.docker.com/reference/api/engine/)：查每个参数的意思。
- [资源限制](https://docs.docker.com/engine/containers/resource_constraints/)、[安全](https://docs.docker.com/engine/security/)、[卷](https://docs.docker.com/engine/storage/volumes/)：阶段 2。

## 数据库、流式输出、锁

- [go-sql-driver/mysql](https://github.com/go-sql-driver/mysql)
- [InnoDB 事务模型](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html)：阶段 2、3。
- [Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)：阶段 3，重点看 `Last-Event-ID`。
- [Redis 分布式锁](https://redis.io/docs/latest/develop/use/patterns/distributed-locks/)：阶段 4。
