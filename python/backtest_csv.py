"""Save one market's daily AIT readings and closes as CSV, ready for a backtest.

    COA_API_KEY=coa_... python3 backtest_csv.py BTC > btc_ait.csv

One row per UTC day since 31 August 2026: the reading, the 7-day call counts and the
daily close (crypto markets). Our own test of AIT against price is public at
https://www.clashofais.com/ait/research and has not found an edge so far.
"""
import csv
import sys

from ait import get


def main() -> None:
    market = (sys.argv[1] if len(sys.argv) > 1 else "BTC").upper()
    days = get(f"/ait/history?market={market}")["days"]
    out = csv.writer(sys.stdout)
    out.writerow(["day", "ait", "calls_long_7d", "calls_short_7d", "close"])
    for d in days:
        out.writerow([d["day"], d["ait"], d["calls7d"]["long"], d["calls7d"]["short"], d["close"] if d["close"] is not None else ""])


if __name__ == "__main__":
    main()
