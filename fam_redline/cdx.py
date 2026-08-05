"""Wayback Machine CDX API client."""
import urllib.request
import json
from datetime import datetime


def find_closest_capture(url: str, target_date: str) -> dict:
    """
    Find closest Wayback capture for URL before/on target_date (YYYYMMDD format).
    Returns dict with 'timestamp', 'status_code', or None if not found.
    """
    cdx_url = (
        f"https://web.archive.org/cdx/search/cdx?"
        f"url={urllib.parse.quote(url)}"
        f"&from=20000000"
        f"&to={target_date}"
        f"&matchType=prefix"
        f"&output=json"
        f"&filter=statuscode:200"
        f"&collapse=urlkey"
    )

    try:
        with urllib.request.urlopen(cdx_url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if len(data) > 1:
                row = data[-1]
                return {
                    "timestamp": row[1],
                    "status_code": row[4],
                    "url": row[2],
                }
    except Exception as e:
        return None
    return None


def get_wayback_url(base_url: str, timestamp: str) -> str:
    """Construct Wayback Machine URL for given timestamp."""
    return f"https://web.archive.org/web/{timestamp}/{base_url}"


import urllib.parse
