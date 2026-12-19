import requests, re, os, json

URL = "https://comix.li/title/9m9r-the-genius-wants-an-ordinary-life"
TITLE = "The Genius Wants an Ordinary Life"
WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL")
STATE_FILE = "last_chapter.txt"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://comix.li/"
}

r = requests.get(URL, headers=headers, timeout=30)
html = r.text
print(f"HTML length: {len(html)}")

latest_num = 0
latest_url = URL

# Cara 1: Cari di JSON Next.js
m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
if m:
    try:
        data = json.loads(m.group(1))
        text_data = json.dumps(data)
        # Cari semua pola chapter
        nums = re.findall(r'"(?:chapter|chapter_number|chapterNumber|num)"\s*:\s*"?(\d+(?:\.\d+)?)"?', text_data)
        if nums:
            latest_num = max([float(x) for x in nums])
            print(f"Ketemu dari NEXT_DATA: {latest_num}")
    except Exception as e:
        print(f"Gagal parse NEXT_DATA: {e}")

# Cara 2: Cari semua link yang ada angka chapter di URL-nya
if latest_num == 0:
    # Cari pola kayak /title/.../chapter-88 atau /chapter/88 atau chapter-88
    patterns = re.findall(r'chapter[-_/](\d+(?:\.\d+)?)', html, re.I)
    if patterns:
        latest_num = max([float(x) for x in patterns])
        print(f"Ketemu dari URL pattern: {latest_num}")
        # Cari URL lengkapnya
        urls = re.findall(r'"([^"]*chapter[-_/]' + str(int(latest_num)) + r'[^"]*)"', html, re.I)
        if urls:
            latest_url = urls[0]
            if not latest_url.startswith("http"):
                latest_url = "https://comix.li" + latest_url

# Cara 3: Cari teks "Chapter 88" di HTML
if latest_num == 0:
    texts = re.findall(r'Chapter\s*(\d+(?:\.\d+)?)', html, re.I)
    if texts:
        latest_num = max([float(x) for x in texts])
        print(f"Ketemu dari teks: {latest_num}")

print(f"Latest num: {latest_num}, URL: {latest_url}")

if latest_num == 0:
    print("Gak nemu chapter, mungkin kena Cloudflare / struktur web berubah")
    exit(0)

# Baca last sent
last_sent = 0
try:
    with open(STATE_FILE) as f:
        last_sent = float(f.read().strip() or 0)
except:
    pass

print(f"Last sent: {last_sent}")

if latest_num > last_sent:
    payload = {
        "embeds": [{
            "title": f"🔔 Update Baru! {TITLE}",
            "description": f"**Chapter {int(latest_num) if latest_num==int(latest_num) else latest_num}** udah rilis, Chi!\n\nBaca di sini 👇\nhttps://comix.li/series/the-genius-wants-an-ordinary-life",
            "url": latest_url,
            "color": 5814783,
            "footer": {"text": "Bot Komik Ochi - comix.li"}
        }]
    }
    res = requests.post(WEBHOOK, json=payload, timeout=20)
    print(f"Kirim ke Discord: {res.status_code}")
    with open(STATE_FILE, "w") as f:
        f.write(str(latest_num))
else:
    print("Belum ada update baru")
