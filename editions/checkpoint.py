#!/usr/bin/env python3
"""Prepare a clean package checkpoint from the official FreeBSD UFS cloud image."""
import argparse
from pathlib import Path
import subprocess

import pexpect

IMAGE = "FreeBSD-15.1-RELEASE-amd64-BASIC-CLOUDINIT-ufs.qcow2.xz"
SHA256 = "e4ca4db889f8559c9b9dfcacc70405c038476f4b6d41649b152d3809a2ed9e1f"
SOURCE = "https://download.freebsd.org/releases/VM-IMAGES/15.1-RELEASE/amd64/Latest/"
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["xfce", "gnome", "plasma", "cwm"])
    parser.add_argument("work_dir", type=Path)
    args = parser.parse_args()
    work = args.work_dir.resolve()
    work.mkdir(parents=True, exist_ok=True)
    disk = work / "packages.qcow2"
    if disk.exists():
        raise FileExistsError(disk)
    subprocess.run(["curl", "-fSL", "--retry", "4", "--proto", "=https", "--proto-redir", "=https",
                    "-o", IMAGE, SOURCE + IMAGE], cwd=work, check=True)
    subprocess.run(["sha256sum", "-c", "-"], input=f"{SHA256}  {IMAGE}\n", text=True, cwd=work, check=True)
    with disk.open("xb") as target:
        subprocess.run(["xz", "-dc", IMAGE], cwd=work, stdout=target, check=True)
    (work / IMAGE).unlink()
    subprocess.run(["qemu-img", "resize", str(disk), "48G"], check=True)
    seed = work / "nocloud"
    seed.mkdir()
    (seed / "meta-data").write_text(f"instance-id: mvm-{args.edition}\nlocal-hostname: fbsd-{args.edition}\n")
    script = (ROOT / "guest/packages.sh").read_text()
    # Run in a subshell to report failures even when set -e aborts the package script.
    (seed / "user-data").write_text(
        f"#!/bin/sh\nexec >/dev/ttyu0 2>&1\nMVM_EDITION={args.edition}; export MVM_EDITION\n"
        f"(\nset -- {args.edition}\n{script}\n)\nstatus=$?\n"
        "printf '\\nMVM_PACKAGE_RESULT=%s\\n' \"$status\"\nsync\n/sbin/shutdown -p now\n")
    subprocess.run(["genisoimage", "-quiet", "-V", "cidata", "-J", "-r", "-o", str(work / "seed.iso"),
                    str(seed)], check=True)
    command = ["-machine", "pc,accel=kvm:tcg", "-cpu", "max", "-smp", "2", "-m", "6144",
               "-display", "none", "-vga", "std", "-serial", "stdio", "-monitor", "none",
               "-rtc", "base=utc", "-nic", "user,model=e1000", "-device", "ich9-ahci,id=sata",
               "-drive", f"if=none,id=os,file={disk},format=qcow2",
               "-device", "ide-hd,bus=sata.0,drive=os,bootindex=1",
               "-drive", f"if=none,id=seed,file={work / 'seed.iso'},media=cdrom,readonly=on,format=raw",
               "-device", "ide-cd,bus=ide.1,drive=seed", "-no-reboot"]
    with (work / "serial.log").open("w") as serial:
        with pexpect.spawn("qemu-system-x86_64", command, encoding="utf-8", codec_errors="replace",
                           echo=False, timeout=10800) as vm:
            import sys
            class Log:
                def write(self, data):
                    serial.write(data)
                    sys.stdout.write(data)
                def flush(self):
                    serial.flush()
                    sys.stdout.flush()
            vm.logfile_read = Log()
            vm.expect(r"(?:^|[\r\n])MVM_PACKAGE_RESULT=(\d+)")
            code = int(vm.match.group(1))
            vm.expect(pexpect.EOF, timeout=600)
            vm.close()
            if code or vm.exitstatus:
                raise RuntimeError(f"Package stage exited with {code}, emulator with {vm.exitstatus}")
    subprocess.run(["qemu-img", "check", "-q", str(disk)], check=True)


if __name__ == "__main__":
    main()
