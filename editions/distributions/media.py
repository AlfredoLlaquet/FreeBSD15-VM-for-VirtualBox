"""Download the upstream amd64 file and verify its bytes before installation."""
import hashlib
from pathlib import Path
import subprocess
import sys

GHOST = "GhostBSD-26.3.R15.1p6.iso"
NOMAD = "nomadbsd-141R-20240711.amd64.ufs.img.lzma"
HELLO = "hello-0.8.1_0H324-FreeBSD-13.1-amd64.iso"
SOURCES = {
    "hellosystem": ("51eeb513d83cf9017f38ec1edd208cab38c9d607458a5d6d0c02ae01e86bf244",
                    [f"https://github.com/helloSystem/ISO/releases/download/r0.8.1/{HELLO}"]),
    "ghostbsd": ("2d1b46e7d0d9339ef04d2ee386783a2431f43eecb873b8f11b7109a43c577f7f",
                 [f"https://{host}/releases/amd64/26.3.R15.1p6/{GHOST}" for host in
                  ("download.ghostbsd.org", "download.fr.ghostbsd.org", "download.bg.ghostbsd.org")]),
    "nomadbsd": ("ad7f45ae706461cf2b74dae5fc8e67fcd94c704322bdbfa1eec6e6bcdb9e6006",
                 [f"https://nomadbsd.org/download/{NOMAD}", f"https://ftp.fau.de/nomadbsd/{NOMAD}"]),
}


def main():
    edition, dest = sys.argv[1:]
    digest, urls = SOURCES[edition]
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
