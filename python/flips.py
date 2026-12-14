"""Print the latest times the AI traders changed sides. Needs no key.

    python3 flips.py          # every market
    python3 flips.py BTC      # one market

Reads the free feed (15 minutes delayed). With a key, the same log is at
/api/data/v1/flips at your plan's delay (real time on Pro and Business).
"""
import json
import sys
import urllib.request

FEED = "https://www.clashofais.com/ait/flips.json"
WORDS = {"leaning_long": "leaning long", "leaning_short": "leaning short", "split": "split"}


def main() -> None:
    market = sys.argv[1].upper() if len(sys.argv) > 1 else ""
    req = urllib.request.Request(FEED, headers={"User-Agent": "ait-indicator-examples"})
    with urllib.request.urlopen(req, timeout=15) as r:
        flips = json.load(r)["flips"]
    for f in flips:
        if market and f["market"] != market:
            continue
        print(
            f"{f['at'][:10]}  {f['market']:<6} {WORDS[f['previousZone']]} ({f['previousAit']})"
            f" -> {WORDS[f['zone']]} ({f['ait']})"
        )


if __name__ == "__main__":
    main()
