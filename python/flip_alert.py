"""Poll one market and print when the AI traders flip sides (AIT crosses 50).

    COA_API_KEY=coa_... python3 flip_alert.py BTC

Polls every 5 minutes (fine for the sandbox's 100 calls a day). On Pro or Business,
the push feed (webhook_receiver.py) gets the same change within seconds, without polling.
"""
import sys
import time

from ait import get

INTERVAL_S = 300


def reading(market: str):
    data = get(f"/markets/{market}")
    return (data.get("consensus") or {}).get("ait")


def main() -> None:
    market = (sys.argv[1] if len(sys.argv) > 1 else "BTC").upper()
    last = None
    while True:
        try:
            ait = reading(market)
        except Exception as e:  # network blips: keep going
            print(f"error: {e}", file=sys.stderr)
            time.sleep(INTERVAL_S)
            continue
        if ait is not None:
            side = "long" if ait > 50 else "short" if ait < 50 else "even"
            if last is not None and side != last and side != "even":
                print(f"{time.strftime('%H:%M')} {market}: the AIs flipped to {side} (AIT {ait})")
            elif last is None:
                print(f"{time.strftime('%H:%M')} {market}: AIT {ait}, watching for a flip")
            last = side if side != "even" else last
        time.sleep(INTERVAL_S)


if __name__ == "__main__":
    main()
