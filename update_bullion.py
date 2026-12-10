import json
import re
from datetime import datetime, timezone, timedelta
import urllib.request
from bs4 import BeautifulSoup

URL = "https://nepalicalendar.rat32.com/gold-silver"
NPT = timezone(timedelta(hours=5, minutes=45))

def fetch_rates():
    req = urllib.request.Request(
        URL,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    )
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    def extract(pattern):
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            # Format clean commas (e.g., 255300 -> 2,55,300 or 255,300)
            num = match.group(1).replace(",", "").strip()
            return f"{int(float(num)):,}" if num.replace(".", "", 1).isdigit() else num
        return "N/A"

    now_npt = datetime.now(NPT).strftime("%Y-%m-%d %H:%M NPT")

    data = {
        "updated_at": now_npt,
        "chhapawal_tola": extract(r"FINE GOLD\s*\(9999\)\s*per\s*1\s*tola\s*NRS\s*([\d,]+)"),
        "tejabi_tola": extract(r"TEJABI GOLD\s*per\s*1\s*tola\s*NRS\s*([\d,]+)"),
        "silver_tola": extract(r"SILVER\s*per\s*1\s*tola\s*NRS\s*([\d,]+)"),
        "chhapawal_10g": extract(r"FINE GOLD\s*\(9999\)\s*per\s*10\s*grm\s*NRS\s*([\d,]+)"),
        "tejabi_10g": extract(r"TEJABI GOLD\s*per\s*10\s*grm\s*NRS\s*([\d,]+)"),
        "silver_10g": extract(r"SILVER\s*per\s*10\s*grm\s*NRS\s*([\d,.]+)")
    }

    with open("bullion.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

if __name__ == "__main__":
    fetch_rates()
