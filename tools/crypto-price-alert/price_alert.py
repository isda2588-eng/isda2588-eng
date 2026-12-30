#!/usr/bin/env python3
"""Simple crypto price alert using public market APIs.

No API key required. Examples:
    python3 price_alert.py --coin BTC --above 100000
    python3 price_alert.py --coin ETH --below 3000 --interval 60
    python3 price_alert.py --coin BTC --above 1 --once
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request


def get_json(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": "crypto-price-alert/1.0"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def fetch_coinbase(coin: str) -> float:
    data = get_json(f"https://api.coinbase.com/v2/prices/{coin}-USD/spot")
    return float(data["data"]["amount"])


def fetch_kraken(coin: str) -> float:
    pair = "XBTUSD" if coin == "BTC" else f"{coin}USD"
    data = get_json(f"https://api.kraken.com/0/public/Ticker?pair={pair}")
    result = data["result"]
    ticker = next(iter(result.values()))
    return float(ticker["c"][0])


def fetch_price(coin: str) -> float:
    """Try public sources in order; raise the last error if all fail."""
    last_error: Exception | None = None
    for fetch in (fetch_coinbase, fetch_kraken):
        try:
            return fetch(coin)
        except Exception as error:  # network, HTTP, or unexpected payload
            last_error = error
    raise RuntimeError(str(last_error))


def alert_triggered(price: float, above: float | None, below: float | None) -> bool:
    if above is not None and price >= above:
        return True
    if below is not None and price <= below:
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Crypto price alert (no API key needed)")
    parser.add_argument("--coin", default="BTC", help="Coin symbol, e.g. BTC or ETH")
    parser.add_argument("--above", type=float, help="Alert when price (USD) is at or above this value")
    parser.add_argument("--below", type=float, help="Alert when price (USD) is at or below this value")
    parser.add_argument("--interval", type=int, default=60, help="Seconds between checks")
    parser.add_argument("--once", action="store_true", help="Check once and exit")
    args = parser.parse_args()

    if args.above is None and args.below is None:
        parser.error("set at least one of --above or --below")
    if args.interval < 5:
        parser.error("--interval must be at least 5 seconds")

    coin = args.coin.upper()
    while True:
        try:
            price = fetch_price(coin)
        except RuntimeError as error:
            print(f"Could not fetch {coin}: {error}", file=sys.stderr)
            if args.once:
                return 1
        else:
            print(f"{coin}: {price:,.8g} USD")
            if alert_triggered(price, args.above, args.below):
                print(f"ALERT: {coin} reached {price:,.8g} USD")
                return 0
            if args.once:
                return 0
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
