# 步 1 · 命令行问一句，模型答一句

> 这张单子是全貌，不用一次看完。平时按 [progress.md](../reference/progress.md) 里的小步走，最后再回来对“验收”。

## 做成什么样

```
$ go run ./cmd/agent
> 你好
（假模型）我收到了：你好
```

读一行问题 → 发给模型 → 打印回答 → 退出。

**这一步不做**：连续对话（第 2 步）、流式输出、重试、工具。没有跨轮的状态，所以 `Session` 也等第 2 步再建。

## 要求

1. 地址、Key、模型名从环境变量读：`LLM_BASE_URL`、`LLM_API_KEY`、`LLM_MODEL`。缺哪个就说缺哪个，不发请求。
2. 回答打印到标准输出，错误打印到标准错误；出错时退出码不是 0。
3. 请求有超时，不会一直等。
4. 只用标准库。
5. 任何输出里都不能出现 API Key。
6. 代码放两处：`cmd/agent/main.go` 只管读配置、组装、启动；其余放进 `internal/` 下的**一个**包，名字自己起。
7. 仓库里放一份 `.env.example`，写占位值；自己用的 `.env` 不进 git。

## 接口长这样

`POST {LLM_BASE_URL}/chat/completions`

请求头：`Content-Type: application/json`，`Authorization: Bearer <Key>`

请求体：

```json
{"model": "fake", "messages": [{"role": "user", "content": "你好"}]}
```

成功（只列用得上的字段）：

```json
{
  "choices": [{"message": {"role": "assistant", "content": "……"}, "finish_reason": "stop"}],
  "usage": {"prompt_tokens": 12, "completion_tokens": 8}
}
```

失败时状态码不是 200，**通常**是：

```json
{"error": {"message": "……", "code": 401}}
```

## 先写设计

写进 `docs/step-01.md`，十行以内，写完说“看设计”：

- 有哪些类型，哪些函数，各自收什么、返回什么？
- 从敲回车到看到回答，中间哪几处可能失败？至少写三处，每处用户会看到什么？
- 谁负责打印错误，谁只负责返回错误？

## 分五小块写，每块都能跑

| 块 | 做到 | 够用的 Go |
|---|---|---|
| 1 | `go mod init github.com/xiaoliangao/go-sandbox`，读一行，原样打印 | [建模块](https://go.dev/doc/tutorial/create-module)、[逐行读](https://gobyexample.com/line-filters) |
| 2 | 把问题变成请求 JSON，打印出来看对不对 | [struct](https://go.dev/tour/moretypes/2)、[JSON](https://gobyexample.com/json) |
| 3 | 发出去，把收到的原文打印出来 | [net/http](https://pkg.go.dev/net/http)、[defer](https://go.dev/tour/flowcontrol/12)、[环境变量](https://gobyexample.com/environment-variables) |
| 4 | 从原文里取出回答，只打印回答 | [JSON 和 Go](https://go.dev/blog/json) |
| 5 | 把每一种失败处理好 | [error](https://gobyexample.com/errors)、[退出码](https://gobyexample.com/exit) |

会阻塞的函数第一个参数是 `ctx`，这是规范里的要求。现在只要会用它设超时就够，原理第 4 步细讲。

## 假模型服务

另开一个终端：

```sh
python3 learn/fake_llm.py
```

`.env` 里这样写：

```sh
LLM_BASE_URL=http://127.0.0.1:18080/v1
LLM_API_KEY=fake-key
LLM_MODEL=fake
```

运行（Zed 里用任务“运行 agent”，效果一样）：

```sh
set -a; . ./.env; set +a
go run ./cmd/agent
```

它会打印收到的请求，对不上时会说哪里不对。

## 验收

写完设计再看这一节。把 `LLM_MODEL` 换成下面的名字，先写下你预期看到什么，再跑：

- [ ] `fake`：看到回答，退出码 0
- [ ] `fake-401`、`fake-429`：看得出是什么问题，退出码不是 0
- [ ] `fake-500`：返回的不是 JSON，报错仍然看得懂
- [ ] `fake-slow`：到时间自己放弃
- [ ] `fake-badjson`、`fake-empty`、`fake-cut`：报错，不崩溃（不出现 `panic`）
- [ ] 关掉假服务再跑：报错说得清连不上哪里
- [ ] 直接回车、按 Ctrl+D、粘贴一段 10 万字的文字：行为是你想好的，不是碰巧的
- [ ] 去掉任意一个环境变量：说清缺哪个
- [ ] 所有报错里都没有 Key
- [ ] `gofmt -l .` 没有输出，`go vet ./...` 通过

单元测试放到第 7 步统一补，这一步先手动验收。

## 做完能回答

1. 为什么 `defer` 关闭响应体要写在检查 `err` 之后？
2. 结构体字段小写开头，JSON 会怎样？为什么？
3. `os.Exit` 和 `defer` 放在一起会出什么事？
4. 状态码是 500 时，`http.Client` 返回的 `err` 是什么？
