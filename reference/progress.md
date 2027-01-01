# 进度

**换电脑或开新会话，从这里接。** 每次收工时更新，AI 每次开工前先读。

## 现在在哪

- 阶段 1 · 步 1：命令行问一句，模型答一句
- 更新于 2027-01-01，最后一次写代码是 2026-12-30
- 正常情况已经通了：输入 `halo`，能打印假模型的回答
- 代码都在 `cmd/agent/main.go` 一个文件里，还没有分包

## 下一小步：第 14 步，看它崩一次，再修好

1. 把 `Model: "fake"` 改成 `Model: "fake-empty"`，运行，会看到 `panic: ... index out of range [0] with length 0`。
2. 意思是列表是空的，却要拿第一个。拿之前先用 `len(response.Choices)` 数一数，是 0 就说一声然后结束。
3. 再运行，确认不崩了，把模型名改回 `"fake"`。

## 这一步还剩什么

一行就是一小步，做完一行再讲下一行：

- [ ] 14 · 一个回答都没有时不崩
- [ ] 15 · 状态不是 200 时说清是什么问题（现在 401 会崩）
- [ ] 16 · 对方一直不回信时，到时间就放弃
- [ ] 17 · 地址、钥匙、模型名改成从环境变量读，写一份 `.env.example`
- [ ] 18 · 错误打印到标准错误，退出码不是 0
- [ ] 19 · 把 `main` 里的逻辑搬进 `internal/` 下的一个包
- [ ] 20 · 过一遍 [任务单](../learn/step-01.md) 的验收，写 `docs/step-01.md`

## 学过的

读键盘输入、变量、结构体、列表、JSON 标签、`Marshal` / `Unmarshal`、发 HTTP 请求、读回信、`if err != nil`、`defer`、`&`。

笔记：[12-30 的笔记](notes/2026-12-30.png)，最下面的四道自测题还没答，下次开工可以从里面挑两道回顾。

## 换一台电脑

1. 装好 Git、Go、Python 3、Zed、Claude Code 和 [GitHub CLI](https://cli.github.com)。
2. 依次运行：

   ```sh
   gh auth login
   gh repo clone xiaoliangao/go-sandbox
   cd go-sandbox
   git config user.email "77035864+xiaoliangao@users.noreply.github.com"
   go install golang.org/x/tools/gopls@latest
   ```

   设邮箱那行不能漏：它不跟着仓库走，漏了提交里可能会带上真实邮箱。
3. 开一个终端，启动假模型：`python3 learn/fake_llm.py`。再开一个终端，运行 `go run ./cmd/agent`，输入 `halo`，能看到回答就说明接上了。
4. 在 `go-sandbox` 文件夹里运行 `claude`，说“开工”。

**Windows**：建议先装 WSL2（Windows 里的 Linux），上面的命令都在它里面运行，就和 Mac 一样。后面用 Docker 也需要它。Zed 里的保存是 `Ctrl+S`。

**两台换着用**：开始前 `git pull`，结束时提交并推送。没推送的东西，另一台看不到。

## 白板

源文件在 [whiteboard/](whiteboard/)，是从 adeck 复制出来的一份。改了白板以后，要重新复制源文件和图片再提交。
