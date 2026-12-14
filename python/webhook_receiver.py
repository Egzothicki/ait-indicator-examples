"""Receive the AIT push feed and verify the signature (standard library only).

    COA_SIGNING_SECRET=... python3 webhook_receiver.py   # listens on :8080

Register it with:  curl -X PUT -H "Authorization: Bearer $COA_API_KEY" -H "Content-Type: application/json" \\
    -d '{"url": "https://your-server.com/coa"}' https://www.clashofais.com/api/data/v1/webhook
"""
import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ["COA_SIGNING_SECRET"].encode()
MAX_AGE_S = 300
seen: set[str] = set()


def verify(header: str, body: bytes) -> bool:
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    t, v1 = parts.get("t", ""), parts.get("v1", "")
    if not t.isdigit() or abs(time.time() - int(t)) > MAX_AGE_S:
        return False
    expected = hmac.new(SECRET, t.encode() + b"." + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, v1)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if not verify(self.headers.get("X-COA-Signature", ""), body):
            self.send_response(401)
            self.end_headers()
            return
        self.send_response(204)  # answer fast, work after
        self.end_headers()
        event = json.loads(body)
        if event["id"] in seen:
            return
        seen.add(event["id"])
        if event["type"] == "consensus.changed":
            c = event["data"]["consensus"]
            print(f"{c.get('market')}: AIT {c.get('ait')}")
        elif event["type"] == "ait.changed":  # a market moved between leaning long, split and leaning short
            d = event["data"]
            print(f"{d['market']}: {d['previousZone']} ({d['previousAit']}) -> {d['zone']} ({d['ait']})")
        else:
            print(event["type"], json.dumps(event["data"])[:200])


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), Handler).serve_forever()
