#!/usr/bin/env python3
"""Local dev server for BayarSaku.

Serves index.html and proxies CoinGecko + Solana RPC so the demo also works
behind restrictive networks / to keep an Analyst API key server-side.

Usage:
  COINGECKO_API_KEY=your_key python3 serve.py        # key optional
  open http://localhost:8931/?cg=/cg&rpc=/rpc
"""
import json
import os
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

CG_BASE = "https://pro-api.coingecko.com/api/v3" if os.environ.get("COINGECKO_API_KEY") else "https://api.coingecko.com/api/v3"
RPC_URL = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")


class Handler(SimpleHTTPRequestHandler):
    def _proxy(self, url, data=None, headers=None):
        req = urllib.request.Request(url, data=data, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body, status, ctype = r.read(), r.status, r.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as e:
            body, status, ctype = e.read(), e.code, "application/json"
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/cg/"):
            headers = {}
            key = os.environ.get("COINGECKO_API_KEY")
            if key:
                headers["x-cg-pro-api-key"] = key
            self._proxy(CG_BASE + self.path[3:], headers=headers)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/rpc":
            data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self._proxy(RPC_URL, data=data, headers={"Content-Type": "application/json"})
        else:
            self.send_error(404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("BayarSaku at http://localhost:8931/?cg=/cg&rpc=/rpc")
    ThreadingHTTPServer(("127.0.0.1", 8931), Handler).serve_forever()
