#!/usr/bin/env python3
"""本地假模型服务，练习用，不联网、不花钱。

启动：python3 learn/fake_llm.py
地址：http://127.0.0.1:18080/v1/chat/completions
用模型名切换行为：fake 正常回答，其余见 MODES。
"""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 18080
MODES = {
    "fake": "正常回答",
    "fake-401": "Key 不对",
    "fake-429": "限流",
    "fake-500": "服务端出错，返回的不是 JSON",
    "fake-slow": "一直不回答（5 分钟）",
    "fake-badjson": "状态码 200，但 JSON 只有半截",
    "fake-empty": "状态码 200，但一个回答都没有",
    "fake-cut": "传到一半断开连接",
}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def reply(self, status, body, ctype="application/json", headers=None, claim=None):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(claim or len(data)))
        self.send_header("Connection", "close")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)
        self.close_connection = True
        print(f"  <- {status}", flush=True)

    def fail(self, status, message, **kw):
        self.reply(status, {"error": {"message": message, "code": status}}, **kw)

    def do_GET(self):
        print(f"-> GET {self.path}", flush=True)
        self.fail(405, "这个接口要用 POST")

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        auth = self.headers.get("Authorization") or ""
        print(f"-> POST {self.path}  Authorization: {'有' if auth else '没有'}", flush=True)
        print(f"  {raw.decode('utf-8', 'replace')[:500]}", flush=True)

        if self.path != "/v1/chat/completions":
            return self.fail(404, f"没有这个路径：{self.path}")
        if not auth.startswith("Bearer ") or not auth[7:].strip():
            return self.fail(401, "缺少请求头 Authorization: Bearer <key>")
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self.fail(400, "请求头 Content-Type 应该是 application/json")
        try:
            req = json.loads(raw)
        except ValueError as e:
            return self.fail(400, f"请求体不是合法的 JSON：{e}")
        if not isinstance(req, dict):
            return self.fail(400, "请求体应该是一个 JSON 对象")
        model, messages = req.get("model"), req.get("messages")
        if model not in MODES:
            return self.fail(404, f"没有这个模型：{model!r}，注意字段名是小写的 model")
        if not isinstance(messages, list) or not messages:
            return self.fail(400, "messages 应该是非空数组，注意字段名是小写的")
        for i, m in enumerate(messages):
            if not isinstance(m, dict) or m.get("role") not in ("system", "user", "assistant", "tool"):
                return self.fail(400, f"messages[{i}].role 不对")
            if not isinstance(m.get("content"), str) or not m["content"].strip():
                return self.fail(400, f"messages[{i}].content 是空的")

        ok = {
            "id": "chatcmpl-fake",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": f"（假模型）我收到了：{messages[-1]['content']}"},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 12, "completion_tokens": 8, "total_tokens": 20},
        }
        data = json.dumps(ok, ensure_ascii=False).encode()
        if model == "fake-401":
            self.fail(401, "API Key 不对")
        elif model == "fake-429":
            self.fail(429, "请求太多，稍后再试", headers={"Retry-After": "2"})
        elif model == "fake-500":
            self.reply(500, "<html><body>Internal Server Error</body></html>".encode(), ctype="text/html")
        elif model == "fake-slow":
            time.sleep(300)
            self.reply(200, ok)
        elif model == "fake-badjson":
            self.reply(200, data[: len(data) // 2])
        elif model == "fake-empty":
            self.reply(200, {**ok, "choices": []})
        elif model == "fake-cut":
            self.reply(200, data[: len(data) // 2], claim=len(data))
        else:
            self.reply(200, ok)


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        print("  客户端先断开了", flush=True)


if __name__ == "__main__":
    print(f"假模型服务：http://{HOST}:{PORT}/v1   按 Ctrl+C 停止")
    for name, desc in MODES.items():
        print(f"  {name:<14}{desc}")
    try:
        Server((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
