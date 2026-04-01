---
name: javascript-page
description: >
  Use this skill whenever a web page cannot be accessed via web_fetch or web_search because
  it is JavaScript-rendered (SPA, single-page app, dynamic portal or dashboard). Triggers include:
  web_fetch returns empty content or a loading shell; the target is a known SPA (research databases,
  government portals, dashboards); page content only appears after JS executes. Also use when
  Playwright or headless Chrome automation is needed for search interaction, result scraping, or
  XHR API interception. Covers the full escalation path: Playwright patterns first, then blocked
  domain resolution (403 host_not_allowed) including guiding the user to add domains in Settings
  and generating a continuation prompt for a new session.
---

# Javascript Page Skill

## When to use

- `web_fetch` returns an empty page, just a shell `<div>`, or a spinner
- The URL is a known SPA (research databases, dashboards, government portals)
- Content only appears after JavaScript executes (search results, dynamic tables)
- You need to interact with a search field or button programmatically
- You see `ERR_INVALID_AUTH_CREDENTIALS` or `403 host_not_allowed` from the network proxy

**Do not use** for ordinary web pages — `web_fetch` handles those fine. This skill starts where JS is needed.

---

## Part 1: Playwright / Headless Chrome

### Setup

**Chrome binary:**
```
/home/claude/.cache/puppeteer/chrome/linux-131.0.6778.204/chrome-linux64/chrome
```

**Standard launch:**
```python
from playwright.sync_api import sync_playwright
import time

CHROME = "/home/claude/.cache/puppeteer/chrome/linux-131.0.6778.204/chrome-linux64/chrome"

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=CHROME,
        args=['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage']
    )
    page = browser.new_page()
    # ... your code here ...
    browser.close()
```

---

### Pattern 1: Load a JS page and extract content

```python
page.goto('https://example.com/spa', timeout=60000)
page.wait_for_load_state('networkidle')   # wait for all XHR to settle
time.sleep(2)                              # extra buffer if needed

content = page.inner_text('body')
print(content)
```

---

### Pattern 2: Interact with a search field

```python
page.goto('https://example.com/search', timeout=60000)
page.wait_for_load_state('networkidle')

# Find and fill the search input
page.fill('input[type="search"]', 'my search term')
# or by placeholder:
page.fill('input[placeholder*="Search"]', 'my search term')

page.keyboard.press('Enter')
# or click a button:
# page.click('button[type="submit"]')

# Wait for results to appear
page.wait_for_selector('.result-item', timeout=15000)
time.sleep(1)

results = page.query_selector_all('.result-item')
for r in results:
    print(r.inner_text())
```

To discover available input selectors when you don't know the page structure:
```python
inputs = page.query_selector_all('input')
for i in inputs:
    print(i.get_attribute('type'), i.get_attribute('placeholder'), i.get_attribute('name'))
```

---

### Pattern 3: XHR/API interception (preferred when available)

Many SPAs call a REST API behind the scenes. Intercepting these is faster and more reliable than DOM scraping. Once you have the API endpoint, you can call it directly in future without a browser.

```python
api_responses = []

def capture(response):
    # Adjust URL filter to match the target API
    if 'api' in response.url or 'search' in response.url or 'query' in response.url:
        try:
            data = response.json()
            api_responses.append({'url': response.url, 'data': data})
        except Exception:
            pass  # not JSON

page.on('response', capture)

page.goto('https://example.com/search', timeout=60000)
page.wait_for_load_state('networkidle')
page.fill('input[type="search"]', 'my search term')
page.keyboard.press('Enter')
page.wait_for_load_state('networkidle')
time.sleep(2)

for r in api_responses:
    print(r['url'])
    print(r['data'])
```

---

### Pattern 4: iframe handling

```python
page.goto('https://example.com', timeout=60000)
page.wait_for_load_state('networkidle')

# List all frames
for frame in page.frames:
    print(frame.url)

# Interact inside a specific iframe
target_frame = next(f for f in page.frames if 'widget' in f.url)
target_frame.fill('input', 'search term')
```

---

### Pattern 5: Decode URL/JWT parameters from a JS app

Some SPAs encode search state as base64 in URLs. Decode to understand or construct API calls directly:

```python
import base64

segment = 'c2VhcmNocHJvZmlsZS1zdGFuZGFyZA=='
# Pad if needed
segment += '=' * (4 - len(segment) % 4)
print(base64.b64decode(segment).decode())  # -> 'searchprofile-standard'
```

---

### Troubleshooting Playwright

| Symptom | Fix |
|---|---|
| `TimeoutError` on goto | Try `wait_until='domcontentloaded'` instead of `'networkidle'`; increase timeout |
| Page loads but content is empty | JS hasn't finished; add `time.sleep(3)` or `wait_for_selector()` |
| `ERR_INVALID_AUTH_CREDENTIALS` | Domain blocked by network sandbox -> go to Part 2 |
| Search field not found | Use the input discovery snippet above to list all inputs |
| Results empty after scraping | Ensure scraping happens inside the `with` block before `browser.close()` |

---

## Part 2: Blocked domain resolution

If Playwright also fails with a network/proxy error (403, `ERR_INVALID_AUTH_CREDENTIALS`), the domain is blocked by Claude's egress proxy. This is a separate issue from JS rendering.

### Step 1: Diagnose

```bash
curl -v --max-time 10 "https://target-domain.example/" 2>&1 | grep -E "x-deny-reason|HTTP/"
```

If you see:
```
< HTTP/1.1 403 Forbidden
< x-deny-reason: host_not_allowed
```
the domain is blocked. Proceed to Step 2.

### Step 2: Confirm current allowlist

The proxy JWT in the `https_proxy` env var contains the `allowed_hosts` claim:

```bash
python3 -c "
import os, base64, json
proxy = os.environ.get('https_proxy', '')
jwt = proxy.split('jwt_')[1].split('@')[0]
payload = jwt.split('.')[1]
payload += '=' * (4 - len(payload) % 4)
data = json.loads(base64.b64decode(payload))
print('allowed_hosts:', data.get('allowed_hosts', 'not found'))
"
```

### Step 3: Guide the user

Tell the user:

> The domain `<domain>` is not in the network allowlist.
> To fix this:
> 1. Go to Settings -> Capabilities (or "Einstellungen -> Fahigkeiten")
> 2. Find the Allowed Domains / Network section
> 3. Add: `*.<domain.tld>` (e.g. `*.fwf.ac.at`)
> 4. Save -- then start a NEW chat session (the token only updates in a new session)

### Step 4: Generate a continuation prompt

Before ending the session, generate a prompt the user can paste into the new session:

```
Task: <original user request>

Context: <summary of what was tried and found so far>

Before starting: test if <domain> is accessible:
  curl -s -o /dev/null -w "%{http_code}" https://<domain>/
Report the result to the user. If 403, stop and inform them. If 200, proceed.

If accessible, use Playwright with Chrome at:
  /home/claude/.cache/puppeteer/chrome/linux-131.0.6778.204/chrome-linux64/chrome
Launch args: --no-sandbox --disable-setuid-sandbox --disable-dev-shm-usage

Approach: <specific instructions: search terms, selectors, API patterns observed, etc.>
```

### Step 5: Zip files if needed

If the user uploaded files relevant to the task, zip them for re-upload in the new session:

```bash
zip -r /mnt/user-data/outputs/session-files.zip /mnt/user-data/uploads/
```

---

## Quick reference

| Situation | Action |
|---|---|
| Page is JS-rendered, domain accessible | Use Playwright -- Part 1 |
| SPA with REST API backend | Prefer XHR interception (Pattern 3) over DOM scraping |
| Playwright gets 403 / proxy error | Diagnose with curl -- Part 2 |
| Domain confirmed blocked | Guide user to Settings, generate continuation prompt |
| Need to resume in new session | Continuation prompt + offer file zip |
