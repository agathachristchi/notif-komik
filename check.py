import requests, re, os, json
from bs4 import BeautifulSoup

URL = "https://comix.li/title/9m9r-the-genius-wants-an-ordinary-life"
TITLE = "The Genius Wants an Ordinary Life"
WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL")
STATE_FILE = "last_chapter.txt"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

# Ambil halaman komik
r = requests.get(URL, headers=headers, timeout=30)
soup = BeautifulSoup(r.text, "html.parser")

# Cari semua link chapter
chapters = []
for a in soup.find_all("a", href=True):
    href = a["href"]
    if "/chapter/" in href or "chapter" in href.lower():
        text = a.get_text(strip=True)
        # Cari angka chapter dari teks
        m = re.search(r"Chapter\s*(\d+(\.\d+)?)", text, re.I)
        if m:
            num = float(m.group(1))
            full_url = href if href.startswith("http") else "https://comix.li" + href
            chapters.append((num, text, full_url))

if not chapters:
    print("Gak nemu chapter, mungkin kena Cloudflare / struktur web berubah")
    exit(0)

chapters.sort()
latest_num, latest_text, latest_url = chapters[-1]
print(f"Latest: {latest_text} -> {latest_url}")

# Baca chapter terakhir yang udah dikirim
last_sent = 0
try:
    with open(STATE_FILE) as f:
        last_sent = float(f.read().strip() or 0)
except:
    last_sent = 0

print(f"Last sent: {last_sent}")

if latest_num > last_sent:
    # Ada chapter baru!
    payload = {
        "embeds": [{
            "title": f"🔔 Update Baru! {TITLE}",
            "description": f"**{latest_text}** udah rilis, Chi!\n\nBaca di sini 👇",
            "url": latest_url,
            "color": 5814783,
            "footer": {"text": "Bot Komik Ochi - comix.li"}
        }]
    }
    res = requests.post(WEBHOOK, json=payload, timeout=20)
    print(f"Kirim ke Discord: {res.status_code}")
    # Simpan chapter terbaru
    with open(STATE_FILE, "w") as f:
        f.write(str(latest_num))
else:
    print("Belum ada update baru")
