"""Advisory checks only. Never run external probes as part of the publishing gate."""
import hashlib
import html
import ipaddress
import re
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit


def sample(url, weekday):
    # Stable weekly rotation, even as new posts are added.
    return (urlsplit(url).hostname != "cdn.omegaxyz.com"
            or int(hashlib.sha256(url.encode()).hexdigest(), 16) % 7 == weekday)


def images(site, weekday):
    found = {}
    for lang in ("zh", "en"):
        for page in sorted((site / lang).rglob("index.html")):
            source = page.read_text(encoding="utf-8")
            for match in re.finditer(r'''<img\b[^>]*?\ssrc=["'](https?://[^"']+)["']''', source, re.I):
                url = html.unescape(match[1]).split("#", 1)[0]
                if sample(url, weekday):
                    found.setdefault(url, str(page.parent.relative_to(site)))
    return found


def probe(url):
    # Never send credentials or follow arbitrary redirects from old WordPress content.
    try:
        u = urlsplit(url)
        if u.scheme != "https" or u.username is not None or u.port not in (None, 443):
            return "Skipped: use a public HTTPS image"
        address = socket.gethostbyname(u.hostname)
        if not ipaddress.ip_address(address).is_global:
            return "Skipped: not a public address"
        target = quote(url, safe=":/?&=%+-._~")
        cmd = ["curl", "-q", "-gsS", "--proto", "=https", "--connect-timeout", "4", "--max-time", "10",
               "--resolve", f"{u.hostname}:443:{address}", "-o", "/dev/null", "-w", "%{http_code} %{content_type}"]
        for method in (["-I"], ["-r", "0-511", "--max-filesize", "1048576"]):
            result = subprocess.run(cmd + method + [target], capture_output=True, text=True)
            status, _, mime = result.stdout.partition(" ")
            if status in ("200", "206") and mime.lower().startswith("image/"):
                return ""
        return f"HTTP {status or 'unknown'}: {mime.split(';')[0] or 'connection failed'}"
    except (OSError, ValueError, UnicodeError):
        return "Image lookup failed"


if __name__ == "__main__":
    urls = images(Path("docs"), datetime.now(timezone.utc).weekday())
    problems = 0
    with ThreadPoolExecutor(max_workers=6) as workers:
        for url, problem in zip(urls, workers.map(probe, urls)):
            if problem:
                problems += 1
                public = urlsplit(url)._replace(query="").geturl()
                print(f"::warning::{urls[url]}: {public} ({problem})")
    print(f"Checked {len(urls)} distinct image URLs; {problems} warnings (non-blocking).")
