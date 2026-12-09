#!/usr/bin/env python3
"""OpenAI-compatible shim -> Google Gemini (dev runs only).

Rewrites any requested model to $SHIM_MODEL (default gemini-3.5-flash-lite)
and forwards /chat/completions to Google's OpenAI-compatible endpoint.
The PLE kit's own model_proxy also listens on localhost:4000, so the
harness container reaches this shim the same way.
"""
import http.server, json, os, urllib.request, socketserver

GOOGLE_BASE = "https://generativelanguage.googleapis.com/v1beta/openai"
GOOGLE_KEY = os.environ["SHIM_GOOGLE_KEY"]
SHIM_MODEL = os.environ.get("SHIM_MODEL", "gemini-3.5-flash-lite")

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("[shim]", fmt % args, flush=True)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            data = json.loads(body or b"{}")
        except Exception:
            data = {}
        requested = data.get("model", "?")
        data["model"] = SHIM_MODEL
        print(f"[shim] model rewrite: {requested} -> {SHIM_MODEL}", flush=True)
        req = urllib.request.Request(
            GOOGLE_BASE + "/chat/completions",
            data=json.dumps(data).encode(),
            headers={"Authorization": f"Bearer {GOOGLE_KEY}",
                     "Content-Type": "application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                out = resp.read()
                self.send_response(200)
        except urllib.error.HTTPError as e:
            out = e.read()
            self.send_response(e.code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        out = b'{"status":"ok","shim":true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", 4000), H) as srv:
        print("[shim] listening on :4000 ->", GOOGLE_BASE, flush=True)
        srv.serve_forever()
