"""Independent, read-only duplicate check for QPC's public sitemap and RSS feed."""

from collections import defaultdict
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET


FEEDS = {
    "wait": "https://www.quickplatesclub.com/wait-is-that-real/descubrimientos/rss.xml",
    "tips": "https://www.quickplatesclub.com/la-barra-y-recetas.xml",
}


def title_key(title):
    folded = unicodedata.normalize("NFKD", title.casefold())
    folded = "".join(c for c in folded if not unicodedata.combining(c))
    return " ".join(re.findall(r"\w+", folded, flags=re.UNICODE))


def article_url(url):
    parts = urlsplit(url.strip())
    if parts.scheme != "https" or parts.hostname not in (
        "www.quickplatesclub.com", "quickplatesclub.com"
    ) or not parts.path.startswith("/"):
        raise ValueError("unexpected article URL")
    return urlunsplit(("https", "www.quickplatesclub.com", parts.path.rstrip("/") or "/", "", ""))


def audit(feeds):
    titles = defaultdict(set)
    repeated_entries = 0
    entries = 0
    for feed_name, body in feeds.items():
        root = ET.fromstring(body)
        if feed_name == "tips":
            urls = [(loc.text or "").strip() for loc in root.findall("./{*}url/{*}loc")]
            for url in urls:
                article_url(url)  # Keep pagination parameters for sitemap comparisons.
            for prefix in ("/recetas/", "/la-barra/preparaciones/"):
                if not any(urlsplit(url).path.startswith(prefix) for url in urls):
                    raise ValueError("missing recipe or drink URLs")
            repeated_entries += len(urls) - len(set(urls))
            entries += len(urls)
            continue
        if root.tag != "rss":
            raise ValueError("unexpected RSS document")
        items = root.findall("./channel/item")
        if not items:
            raise ValueError("empty RSS feed")
        seen_in_feed = set()
        for item in items:
            title = title_key(item.findtext("title", ""))
            url = article_url(item.findtext("link", ""))
            if len(title) < 12:
                raise ValueError("missing article title")
            if url in seen_in_feed:
                repeated_entries += 1
            seen_in_feed.add(url)
            titles[title].add(url)
            entries += 1
    repeated_titles = sum(len(urls) - 1 for urls in titles.values() if len(urls) > 1)
    return entries, repeated_entries, repeated_titles


def main():
    feeds = {}
    for name, url in FEEDS.items():
        request = Request(url, headers={"User-Agent": "QPC-repetition-audit/1.0"})
        with urlopen(request, timeout=15) as response:
            body = response.read(2_000_001)
            if response.status != 200 or not body or len(body) > 2_000_000:
                raise ValueError("invalid RSS response")
            feeds[name] = body
    entries, repeated_entries, repeated_titles = audit(feeds)
    print(f"Audited {entries} public entries across {len(feeds)} feeds")
    print(f"Repeated entries within a feed: {repeated_entries}; titles on distinct URLs: {repeated_titles}")
    return 1 if repeated_entries or repeated_titles else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"Repetition audit unavailable: {type(error).__name__}: {error}", file=sys.stderr)
        sys.exit(1)
