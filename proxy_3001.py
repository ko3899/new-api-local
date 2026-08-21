#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地反向代理：监听 3001，转发到 3000，并移除请求体中的 thinking 字段。
用于解决客户端发送 thinking.budget_tokens 导致上游返回 400 的问题。
"""

import http.server
import http.client
import json
import os
import sys

TARGET_HOST = os.environ.get("PROXY_TARGET_HOST", "localhost")
TARGET_PORT = int(os.environ.get("PROXY_TARGET_PORT", "3000"))
LISTEN_HOST = os.environ.get("PROXY_LISTEN_HOST", "0.0.0.0")
LISTEN_PORT = int(os.environ.get("PROXY_LISTEN_PORT", "3001"))


class ProxyHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _strip_thinking(self, body: bytes) -> bytes:
        if not body:
            return body
        try:
            data = json.loads(body.decode("utf-8"))
        except Exception:
            return body
        if not isinstance(data, dict):
            return body
        changed = False
        # 删除所有 thinking 相关字段
        for key in list(data.keys()):
            if key == "thinking" or key.startswith("thinking_"):
                del data[key]
                changed = True
        if not changed:
            return body
        return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def _proxy(self):
        method = self.command
        content_length = self.headers.get("Content-Length")
        body = b""
        if content_length:
            try:
                body = self.rfile.read(int(content_length))
            except Exception:
                pass

        # 对 chat completions 请求移除 thinking 字段
        if method == "POST" and self.path.rstrip("/") in ("/v1/chat/completions",):
            body = self._strip_thinking(body)

        # 转发到目标服务
        headers = {key: val for key, val in self.headers.items() if key.lower() not in ("host", "content-length")}
        try:
            conn = http.client.HTTPConnection(TARGET_HOST, TARGET_PORT, timeout=300)
            conn.request(method, self.path, body=body, headers=headers)
            resp = conn.getresponse()
        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
            return

        self.send_response(resp.status)
        # 复制响应头，跳过由服务器自动处理的几个头
        for h, v in resp.getheaders():
            hl = h.lower()
            if hl in ("transfer-encoding", "content-length", "connection", "keep-alive"):
                continue
            self.send_header(h, v)
        self.end_headers()

        # 流式转发响应体
        try:
            while True:
                chunk = resp.read(8192)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except Exception:
            pass
        finally:
            conn.close()

    def do_GET(self):
        self._proxy()

    def do_POST(self):
        self._proxy()

    def do_PUT(self):
        self._proxy()

    def do_DELETE(self):
        self._proxy()

    def do_OPTIONS(self):
        self._proxy()

    def do_HEAD(self):
        self._proxy()

    def log_message(self, format, *args):
        # 输出到控制台，便于调试
        print(f"[PROXY] {self.address_string()} - {format % args}")


def main():
    server = http.server.HTTPServer((LISTEN_HOST, LISTEN_PORT), ProxyHandler)
    print(f"[PROXY] Listening on {LISTEN_HOST}:{LISTEN_PORT} -> {TARGET_HOST}:{TARGET_PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[PROXY] Stopping...")
        server.shutdown()


if __name__ == "__main__":
    main()
