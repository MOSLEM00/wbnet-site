#!/usr/bin/env python3
# Fetches public posts from a Telegram channel preview page (t.me/s/<channel>)
# and generates a static RTL Persian website (index.html).
import html
import re
import sys
import urllib.request

CHANNEL = sys.argv[1] if len(sys.argv) > 1 else "wbnet"
PAGES = 5

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")

def parse(page_html):
    posts = []
    blocks = re.split(r'data-post="', page_html)[1:]
    for block in blocks:
        m = re.match(r'([\w]+)/(\d+)"', block)
        if not m:
            continue
        post_id = int(m.group(2))
        text_m = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', block, re.S)
        text = text_m.group(1) if text_m else ""
        time_m = re.search(r'<time datetime="([^"]+)"', block)
        date = time_m.group(1)[:10] if time_m else ""
        photo_m = re.search(r"background-image:url\('([^']+)'\)", block)
        photo = photo_m.group(1) if photo_m else ""
        if text or photo:
            posts.append({"id": post_id, "text": text, "date": date, "photo": photo})
    return posts

all_posts = {}
before = None
for _ in range(PAGES):
    url = f"https://t.me/s/{CHANNEL}" + (f"?before={before}" if before else "")
    try:
        page = fetch(url)
    except Exception as e:
        print("fetch failed:", url, e)
        break
    posts = parse(page)
    if not posts:
        break
    for p in posts:
        all_posts[p["id"]] = p
    before = min(p["id"] for p in posts)

posts = sorted(all_posts.values(), key=lambda p: -p["id"])
print(f"{len(posts)} posts fetched from @{CHANNEL}")

cards = []
for p in posts:
    img = f'<img src="{html.escape(p["photo"])}" loading="lazy" alt="">' if p["photo"] else ""
    cards.append(f"""
    <article class="post">
      {img}
      <div class="body">{p["text"]}</div>
      <footer>
        <span>{p["date"]}</span>
        <a href="https://t.me/{CHANNEL}/{p["id"]}" target="_blank" rel="noopener">مشاهده در تلگرام</a>
      </footer>
    </article>""")

page = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VPN CLUB</title>
<style>
  body {{ font-family: Tahoma, sans-serif; background:#0f172a; color:#e2e8f0; margin:0; padding:16px; }}
  header {{ text-align:center; padding:24px 0; }}
  header h1 {{ margin:0 0 8px; }}
  header a {{ color:#38bdf8; text-decoration:none; }}
  main {{ max-width:720px; margin:0 auto; display:flex; flex-direction:column; gap:16px; }}
  .post {{ background:#1e293b; border-radius:12px; padding:16px; line-height:2; overflow-wrap:break-word; }}
  .post img {{ width:100%; border-radius:8px; margin-bottom:12px; }}
  .post a {{ color:#38bdf8; }}
  .post footer {{ display:flex; justify-content:space-between; color:#94a3b8; font-size:13px; margin-top:12px; }}
</style>
</head>
<body>
<header>
  <h1>VPN CLUB</h1>
  <a href="https://t.me/{CHANNEL}">@{CHANNEL} در تلگرام</a>
</header>
<main>
{''.join(cards)}
</main>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(page)
print("index.html written")
