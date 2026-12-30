# Crypto Price Alert

A small Python tool that watches a crypto price and alerts you when it crosses
your target. No API key and no extra packages required — Python 3.10+ only.

## Usage

Alert when Bitcoin reaches 100,000 USD:

```bash
python3 price_alert.py --coin BTC --above 100000
```

Alert when Ethereum falls to 3,000 USD, checking every 30 seconds:

```bash
python3 price_alert.py --coin ETH --below 3000 --interval 30
```

Check the price once and exit:

```bash
python3 price_alert.py --coin BTC --above 100000 --once
```

Prices come from public Coinbase/Kraken market data, with automatic fallback
between sources. This tool only reads public prices; it cannot trade or
access any account.
