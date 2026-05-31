import httpx, re

r = httpx.get(
    'https://www.google.com/finance/quote/MTARTECH:NSE',
    headers={'User-Agent': 'Mozilla/5.0 Chrome/124.0.0.0 Safari/537.36', 'Accept': 'text/html,*/*'},
    verify=False, timeout=10, follow_redirects=True
)
print('Status:', r.status_code, 'Length:', len(r.text))
# Dump middle of HTML where price usually is
print('=== HTML 10000-12000 ===')
print(r.text[10000:12000])

