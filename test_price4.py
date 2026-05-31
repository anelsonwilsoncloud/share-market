import httpx, time, logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

_BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://finance.yahoo.com/",
}

symbol = "MTARTECH.NS"
params = {"range": "1d", "interval": "1d", "includePrePost": "false"}
for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
    url = f"https://{host}/v8/finance/chart/{symbol}"
    try:
        with httpx.Client(verify=False, timeout=10) as c:
            r = c.get(url, headers=_BROWSER_HEADERS, params=params)
        print(f"Host {host}: status={r.status_code}")
        if r.status_code == 200:
            meta = r.json()["chart"]["result"][0]["meta"]
            raw = float(meta.get("regularMarketPrice") or meta.get("previousClose") or 0)
            print(f"  Price: {raw}")
        elif r.status_code == 429:
            print("  RATE LIMITED")
            time.sleep(1)
        else:
            print(f"  Body: {r.text[:200]}")
    except Exception as e:
        print(f"  Exception: {e}")

