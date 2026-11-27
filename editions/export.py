#!/usr/bin/env python3
"""Configure a FreeBSD package checkpoint and export a sector-checked standalone VDI."""
import functools
import http.server
from pathlib import Path
import secrets
import shlex
import subprocess
import sys
import tarfile
import tempfile
import threading
import time

from emulator import machine
from remote import Guest, available_port


def finish_first_boot(work):
    # Checkpoints produced while the first-boot script powered off may still
    # contain FreeBSD's sentinel and cached user_data. Supply a harmless final
    # NoCloud seed for those disks. A completed first boot ignores this CD.
    seed = work / "finish-firstboot"
    seed.mkdir()
    (seed / "meta-data").write_text("instance-id: mvm-finish-firstboot\n")
    (seed / "user-data").write_text(
        "#!/bin/sh\nset -eu\n"
        "sysrc nuageinit_enable=NO firstboot_pkg_upgrade_enable=NO sshd_enable=YES\n"
        "rm -f /firstboot /firstboot-reboot /var/cache/nuageinit/runcmds /var/cache/nuageinit/user_data\n")
    iso = work / "finish-firstboot.iso"
    subprocess.run(["genisoimage", "-quiet", "-V", "cidata", "-J", "-r", "-o", str(iso), str(seed)], check=True)
    return iso


def wait_for_login(guest, process, console):
    deadline = time.monotonic() + 550
    report_after = 0
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Checkpoint powered off before login: " + console.read_text(errors="replace")[-4000:])
        if time.monotonic() >= report_after and console.exists():
            print(console.read_text(errors="replace")[-2000:], flush=True)
            report_after = time.monotonic() + 45
        try:
            answer = guest.run("id -un", timeout=12)
            if answer.returncode == 0 and answer.stdout.strip() == "desktop":
                return
        except subprocess.TimeoutExpired:
            pass
        time.sleep(3)
    raise RuntimeError("Checkpoint login timed out: " + console.read_text(errors="replace")[-4000:])


def main():
    edition = sys.argv[1]
    if edition not in ("xfce", "gnome", "plasma", "cwm"):
        raise ValueError(edition)
    disk = Path(sys.argv[2]).resolve(strict=True)
    out = Path(sys.argv[3]).resolve()
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sources = Path(__file__).resolve().parents[1] / "guest"
    with tempfile.TemporaryDirectory(dir=out.parent) as directory, tempfile.TemporaryDirectory() as sockets:
        work = Path(directory)
        web = work / "web"
        web.mkdir()
        bundle = secrets.token_hex(20) + ".tgz"
        with tarfile.open(web / bundle, "w:gz") as archive:
            for name in ["gdm.sh", "greeter.sh", "provision.sh", "plasma-session.sh", "plasma-kwin.sh", "cwm"]:
                archive.add(sources / name, arcname=name)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=web)
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                host = Path(sockets)
                evidence = out.parent / "provision-log"
                evidence.mkdir(exist_ok=True)
                port = available_port()
                guest = Guest(host, port, "OpenSesame", "CheckOut_TheCrumbs.org")
                overlay = work / "configured.qcow2"
                subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "qcow2", "-b",
                                str(disk), str(overlay)], check=True)
                seed = finish_first_boot(work)
                with machine(overlay, "qcow2", 6144, host, port, evidence, disposable=False, seed=seed) as (_, vm):
                    wait_for_login(guest, vm, evidence / "console.log")
                    url = f"http://10.0.2.2:{server.server_port}/{bundle}"
                    command = ("set -e; mkdir -p /tmp/mvm-edition; cd /tmp/mvm-edition; "
                               f"fetch -qo bundle.tgz {shlex.quote(url)}; tar -xzf bundle.tgz; "
                               f"/bin/sh provision.sh {edition}; cd /; rm -r /tmp/mvm-edition; sync; "
                               "/sbin/shutdown -p now && echo MVM_SHUTDOWN_SCHEDULED")
                    # Provisioning removes the build machine's SSH host keys. Request
                    # the clean shutdown through the already authenticated connection.
                    result = guest.root(command, 900)
                    if "MVM_SHUTDOWN_SCHEDULED" not in result.stdout.splitlines():
                        raise RuntimeError("The guest did not schedule a clean shutdown: " + result.stdout[-3500:])
                    print(result.stdout, flush=True)
                    vm.wait(timeout=300)
                    if vm.returncode:
                        raise RuntimeError(f"QEMU exited with status {vm.returncode}")
            finally:
                server.shutdown()
                worker.join()
        subprocess.run(["qemu-img", "check", "-q", str(overlay)], check=True)
        exported = work / "standalone.vdi"
        subprocess.run(["qemu-img", "convert", "-p", "-O", "vdi", str(overlay), str(exported)], check=True)
        subprocess.run(["qemu-img", "compare", str(overlay), str(exported)], check=True)
        exported.rename(out)


if __name__ == "__main__":
    main()
