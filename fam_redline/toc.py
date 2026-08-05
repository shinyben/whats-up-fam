"""Fetch FAM table of contents dynamically."""
import urllib.request
import json
from bs4 import BeautifulSoup

VOLUME_TITLES = {
    "01FAM": "1 FAM — Organization",
    "02FAM": "2 FAM — Posts",
    "03FAM": "3 FAM — Personnel",
    "04FAM": "4 FAM — Financial Management",
    "05FAM": "5 FAM — Information and Technology Management",
    "06FAM": "6 FAM — Security",
    "07FAM": "7 FAM — Consular Affairs",
    "08FAM": "8 FAM — Nationality and Passports",
    "09FAM": "9 FAM — Visas",
    "10FAM": "10 FAM — Special Coordination",
    "11FAM": "11 FAM — Publications, Records, and Correspondence",
    "12FAM": "12 FAM — Diplomatic Security",
    "13FAM": "13 FAM — Overseas Buildings",
    "14FAM": "14 FAM — Acquisitions",
    "15FAM": "15 FAM — Public and Congressional Affairs",
    "16FAM": "16 FAM — Medical Program",
    "18FAM": "18 FAM — Foreign Service Institute",
    "19FAM": "19 FAM — Cybersecurity",
    "20FAM": "20 FAM — Data and AI Management",
}


def fetch_toc(volume: str) -> dict:
    """Fetch TOC for a volume from live FAM."""
    url = f"https://fam.state.gov/FAM/{volume}/TOC.html"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            html = resp.read().decode("utf-8")
            return parse_toc_html(html, volume)
    except Exception as e:
        print(f"Error fetching TOC for {volume}: {e}")
        return None


def parse_toc_html(html: str, volume: str) -> dict:
    """Parse FAM TOC HTML to tree structure."""
    soup = BeautifulSoup(html, "lxml")
    section = soup.find("div", class_="WordSection1")
    if section is None:
        section = soup.body

    tree = {"volume": volume, "items": []}

    # Basic implementation: find all toc-related elements and build hierarchy
    for link in section.find_all("a", href=True):
        href = link["href"]
        text = link.get_text(strip=True)
        if href.endswith(".html") and text:
            subchapter_id = href.replace(".html", "")
            tree["items"].append({
                "id": subchapter_id,
                "url": f"https://fam.state.gov/FAM/{volume}/{href}",
                "title": text,
            })

    return tree
