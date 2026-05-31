import httpx, re

r = httpx.get(
    'https://www.google.com/finance/quote/MTARTECH:NSE',
    headers={'User-Agent': 'Mozilla/5.0 Chrome/124.0.0.0 Safari/537.36', 'Accept': 'text/html,*/*'},
    verify=False, timeout=10, follow_redirects=True
)
# Find all number-like patterns in 4000+ range (stock prices)
nums = re.findall(r'[^\w]([3-9]\d{3}(?:\.\d+)?)[^\w]', r.text)
print('Numbers in 3000-9999 range found:', set(nums))

# Search around MTARTECH
idx = r.text.find('MTARTECH')
if idx >= 0:
    print('Context around MTARTECH:', r.text[idx:idx+500])
else:
    print('MTARTECH not found in HTML')
    # check first 2000 chars
    print(r.text[:2000])

