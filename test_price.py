import httpx, re

# Test Google Finance
r = httpx.get(
    'https://www.google.com/finance/quote/MTARTECH:NSE',
    headers={'User-Agent': 'Mozilla/5.0 Chrome/124.0.0.0 Safari/537.36', 'Accept': 'text/html,*/*'},
    verify=False, timeout=10, follow_redirects=True
)
print('Status:', r.status_code, 'Length:', len(r.text))

# Search for price value around 7786 (MTAR current price)
for m in re.finditer(r'7[678]\d\d[\.,]\d+', r.text):
    start = max(0, m.start()-100)
    end = min(len(r.text), m.end()+100)
    print(f'Found price-like: {m.group()} context: ...{r.text[start:end]}...')
    break

# Try common Google Finance patterns
patterns = [
    r'data-last-price="([^"]+)"',
    r'jsname="vWLAgc"[^>]*>([0-9,\.]+)',
    r'class="YMlKec fxKbKc"[^>]*>([^<]+)',
    r'class="YMlKec[^"]*"[^>]*>([0-9,\.]+)',
    r'"price":\s*([0-9\.]+)',
]
for pat in patterns:
    m = re.search(pat, r.text)
    if m:
        print(f'Pattern: {m.group(1)}')
