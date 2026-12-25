import argparse
import csv
import html
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

RSS_URL = "https://doctorhwang.tistory.com/rss"
INDEX_LOG = Path(__file__).parent / "config" / "gsc_index.csv"
FIELDS = ["date", "post_url", "status"]
STATUSES = ["requested", "indexed", "failed"]
DONE_STATUSES = {"requested", "indexed"}
START_DATE = "2026-12-21"


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def published_posts() -> list[dict]:
    with urllib.request.urlopen(RSS_URL, timeout=20) as response:
        root = ET.fromstring(response.read())
    return [
        {
            "date": parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d"),
            "title": html.unescape(item.findtext("title")),
            "post_url": item.findtext("link"),
        }
        for item in root.iter("item")
    ]


def pending_posts() -> list[dict]:
    done = {row["post_url"] for row in read_rows(INDEX_LOG) if row["status"] in DONE_STATUSES}
    posts = [
        post for post in published_posts()
        if post["date"] >= START_DATE and post["post_url"] not in done
    ]
    return sorted(posts, key=lambda post: post["date"])


def record(post_url: str, status: str) -> None:
    is_new = not INDEX_LOG.exists()
    with open(INDEX_LOG, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "post_url": post_url,
            "status": status,
        })


def main():
    parser = argparse.ArgumentParser(description="서치콘솔 색인 요청 대기 목록 조회 및 결과 기록")
    parser.add_argument("--record", nargs=2, metavar=("URL", "STATUS"), help=f"STATUS: {', '.join(STATUSES)}")
    args = parser.parse_args()

    if args.record:
        post_url, status = args.record
        if status not in STATUSES:
            parser.error(f"STATUS는 {', '.join(STATUSES)} 중 하나여야 합니다")
        record(post_url, status)
        print(f"기록: {post_url} {status}")
        return

    posts = pending_posts()
    print(f"색인 요청 대기: {len(posts)}건")
    for post in posts:
        print(f"  [{post['date']}] {post['title']}\n    {post['post_url']}")


if __name__ == "__main__":
    main()
