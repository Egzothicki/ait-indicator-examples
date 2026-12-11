"""Print every market's AIT reading. Uses COA_API_KEY if set, otherwise the free delayed sample."""
import json
import os
import urllib.request

BASE = "https://www.clashofais.com/api/data/v1"


def get(path: str) -> dict:
    key = os.environ.get("COA_API_KEY", "").strip()
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "ait-examples/1.0"})
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def label(ait: int) -> str:
    return "leaning long" if ait >= 65 else "leaning short" if ait <= 35 else "split"


def main() -> None:
    data = get("/consensus") if os.environ.get("COA_API_KEY") else get("/sample")
    markets = data.get("markets") or data.get("consensus") or []
    print(f"AIT readings ({data.get('delayMinutes', '?')} min delayed)\n")
    for m in markets:
        if m.get("ait") is None:
            continue
        c = m["calls7d"]
        print(f"{m['market']:>6}  {m['ait']:>3}/100  {label(m['ait']):<14} {c['long']:>3} long / {c['short']:>3} short calls in 7 days")


if __name__ == "__main__":
    main()
