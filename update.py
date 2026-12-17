#!/usr/bin/env python3
# Fetches public posts from a Telegram channel preview page (t.me/s/<channel>),
# categorizes them, and generates a static RTL Persian website (index.html)
# with section filters: clients, configs, websites, software, anonymity.
import html
import re
import sys
import urllib.request

CHANNEL = sys.argv[1] if len(sys.argv) > 1 else "wbnet"
PAGES = 8

CATEGORIES = [
    ("clients", "معرفی کلاینت", ["کلاینت", "v2rayng", "v2rayn", "hiddify", "happ", "sing-box", "singbox", "amnezia", "nekobox", "streisand", "foxray", "karing"]),
    ("configs", "معرفی کانفیگ و ساب لینک", ["کانفیگ", "ساب لینک", "سابسکریپشن", "subscription", "vless", "vmess", "reality", "trojan", "shadowsocks", "hysteria", "wireguard", "کانفیگ‌ها"]),
    ("sites", "معرفی سایت", ["وب‌سایت", "وبسایت", "معرفی سایت", "سایت "]),
    ("software", "معرفی نرم‌افزار", ["نرم‌افزار", "نرم افزار", "برنامه", "ابزار", "اپلیکیشن", "مرورگر"]),
    ("anonymous", "ناشناس ماندن", ["ناشناس", "حریم خصوصی", "اثرانگشت", "آنتی‌دیتکت", "antidetect", "anti-detect", "حریم‌خصوصی"]),
]

def categorize(text_html):
    plain = re.sub(r"<[^>]+>", " ", text_html).lower()
    for key, _label, keywords in CATEGORIES:
        if any(k.lower() in plain for k in keywords):
            return key
    return "other"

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
            posts.append({"id": post_id, "text": text, "date": date, "photo": photo,
                          "cat": categorize(text)})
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

labels = {k: v for k, v, _ in CATEGORIES}
labels["other"] = "سایر پست‌ها"

nav = ['<button class="chip active" data-filter="all">همه پست‌ها</button>']
for key, label, _ in CATEGORIES:
    nav.append(f'<button class="chip" data-filter="{key}">{label}</button>')
nav.append('<button class="chip" data-filter="other">سایر پست‌ها</button>')

cards = []
for p in posts:
    img = f'<img src="{html.escape(p["photo"])}" loading="lazy" alt="">' if p["photo"] else ""
    cards.append(f"""
    <article class="post" data-cat="{p["cat"]}">
      <div class="tag">{labels[p["cat"]]}</div>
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
  header {{ text-align:center; padding:24px 0 8px; }}
  header h1 {{ margin:0 0 8px; }}
  header a {{ color:#38bdf8; text-decoration:none; }}
  nav {{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; max-width:820px; margin:16px auto; }}
  .chip {{ background:#1e293b; color:#e2e8f0; border:1px solid #334155; border-radius:999px;
           padding:8px 16px; cursor:pointer; font-family:inherit; font-size:14px; }}
  .chip.active {{ background:#0284c7; border-color:#0284c7; color:#fff; }}
  main {{ max-width:720px; margin:0 auto; display:flex; flex-direction:column; gap:16px; }}
  .post {{ background:#1e293b; border-radius:12px; padding:16px; line-height:2; overflow-wrap:break-word; }}
  .post img {{ width:100%; border-radius:8px; margin-bottom:12px; }}
  .post a {{ color:#38bdf8; }}
  .tag {{ display:inline-block; background:#0c4a6e; color:#7dd3fc; border-radius:999px;
          padding:2px 12px; font-size:12px; margin-bottom:10px; }}
  .post footer {{ display:flex; justify-content:space-between; color:#94a3b8; font-size:13px; margin-top:12px; }}
  .hidden {{ display:none; }}
</style>
</head>
<body>
<header>
  <h1>VPN CLUB</h1>
  <a href="https://t.me/{CHANNEL}">@{CHANNEL} در تلگرام</a>
</header>
<nav>{''.join(nav)}</nav>
<main>
{''.join(cards)}
</main>
<script>
document.querySelectorAll('.chip').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    document.querySelectorAll('.chip').forEach(function (b) {{ b.classList.remove('active'); }});
    btn.classList.add('active');
    var f = btn.dataset.filter;
    document.querySelectorAll('.post').forEach(function (post) {{
      post.classList.toggle('hidden', f !== 'all' && post.dataset.cat !== f);
    }});
    window.scrollTo({{ top: 0, behavior: 'smooth' }});
  }});
}});
</script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as fh:
    fh.write(page)
print("index.html written")
