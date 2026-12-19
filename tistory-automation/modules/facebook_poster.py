import csv
import json
import os
from datetime import datetime
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

from modules.threads_poster import _clean_summary

ENABLED = os.environ.get("FACEBOOK_ENABLED", "False").lower() == "true"
GRAPH_VERSION = "v21.0"
POSTED_LOG = Path(__file__).parent.parent / "logs" / "facebook_backfill.csv"


def post_to_facebook(summary: str, post_url: str, title: str = "") -> bool:
    if not ENABLED:
        return False

    page_id = os.environ.get("FACEBOOK_PAGE_ID", "")
    page_token = os.environ.get("FACEBOOK_PAGE_TOKEN", "")
    if not page_id or not page_token:
        print("  [Facebook] FACEBOOK_PAGE_ID, FACEBOOK_PAGE_TOKEN 미설정 — 건너뜀")
        return False

    params = {
        "message": _clean_summary(summary),
        "link": post_url,
        "access_token": page_token,
    }
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/feed"
    req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode("utf-8"), method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            result = json.loads(r.read().decode("utf-8"))
        if not result.get("id"):
            return False
        _record_posted(title, post_url)
        return True
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"  [Facebook] 포스팅 실패: HTTP {e.code} {body}")
        return False
    except Exception as e:
        print(f"  [Facebook] 포스팅 실패: {e}")
        return False


def _record_posted(title: str, post_url: str) -> None:
    POSTED_LOG.parent.mkdir(parents=True, exist_ok=True)
    is_new = not POSTED_LOG.exists()
    with open(POSTED_LOG, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["date", "title", "post_url", "ok"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), title, post_url, "✓"])
