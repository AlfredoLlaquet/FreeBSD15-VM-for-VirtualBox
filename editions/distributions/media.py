"""Download the upstream amd64 file and verify its bytes before installation."""
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

GHOST = "GhostBSD-26.3.R15.1p6.iso"
NOMAD = "nomadbsd-141R-20240711.amd64.ufs.img.lzma"
SOURCES = {
    "ghostbsd": ("2d1b46e7d0d9339ef04d2ee386783a2431f43eecb873b8f11b7109a43c577f7f",
                 [f"https://{host}/releases/amd64/26.3.R15.1p6/{GHOST}" for host in
                  ("download.ghostbsd.org", "download.fr.ghostbsd.org", "download.bg.ghostbsd.org")]),
    "nomadbsd": ("ad7f45ae706461cf2b74dae5fc8e67fcd94c704322bdbfa1eec6e6bcdb9e6006",
                 [f"https://nomadbsd.org/download/{NOMAD}", f"https://ftp.fau.de/nomadbsd/{NOMAD}"]),
}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a" and (href := dict(attrs).get("href")):
            self.hrefs.append(href)


def hypr_media():
    for page in ["https://hyprbsd.org/", "https://hyprbsd.org/releases.html", "https://hyprbsd.org/download/"]:
        try:
            with urlopen(page, timeout=25) as response:
                html = response.read().decode()
                final_url = response.geturl()
        except OSError as error:
            print(f"{page}: {error}", flush=True)
            continue
        links = Links()
        links.feed(html)
        sources = [urljoin(final_url, a) for a in links.hrefs if urlsplit(a).path.lower().endswith(".iso")]
        hashes = re.findall(r"\b[0-9a-fA-F]{64}\b", html)
        if sources:
            print("Upstream ISO links:", sources[:8], "SHA256 values:", hashes[:8], flush=True)
        if len(set(hashes)) == 1 and sources and all(s.startswith("https://") for s in sources):
            return hashes[0].lower(), list(dict.fromkeys(sources))
    raise RuntimeError("No unambiguous ISO and checksum on the official HyprBSD release pages")


def main():
    edition, dest = sys.argv[1:]
    digest, urls = hypr_media() if edition == "hyprbsd" else SOURCES[edition]
    target = Path(dest)
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".part")
    for url in urls:
        print(f"Fetching {url}", flush=True)
        result = subprocess.run(["curl", "-fsSL", "--retry", "2", "--connect-timeout", "12",
                                 "--speed-limit", "8192", "--speed-time", "60", "--proto", "=https",
                                 "--proto-redir", "=https", "-o", str(partial), url])
        if result.returncode == 0:
            with partial.open("rb") as data:
                actual = hashlib.file_digest(data, "sha256").hexdigest()
            if digest == actual:
                partial.replace(target)
                print(f"SHA256 {digest}  {target.name}", flush=True)
                return
            print(f"Digest mismatch from {url}: {actual}", flush=True)
    partial.unlink(missing_ok=True)
    raise SystemExit(f"Could not download the verified image for {edition}")


if __name__ == "__main__":
    main()
