"""Boot an archived disk twice in VirtualBox and exercise its native graphical terminal."""
from pathlib import Path
import os
import re
import secrets
import shlex
import subprocess
import sys
import tempfile
import time

from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vbox import machine

# RAM in MiB, firmware, login, installed user process, and FreeBSD base.
PROFILES = {
    "ghostbsd": (8192, "bios", "desktop", "mate-panel", "15.1"),
    "nomadbsd": (4096, "bios", "nomad", "xfce4-panel", "14.1"),
    "hyprbsd": (8192, "efi", "desktop", "Hyprland", "15.1"),
}


def line(keyboard, text):
    keyboard.type_text(text)
    keyboard.key("ret")
    time.sleep(0.8)


def painted(path):
    with Image.open(path) as image:
        colors = image.convert("RGB").resize((160, 120)).getcolors(20000)
        return len(colors) > 128


def probe(keyboard, evidence, serial, edition, boot):
    _, _, user, session, version = PROFILES[edition]
    shot = evidence / f"screen-{boot}.png"
    deadline = time.monotonic() + 600
    token = secrets.token_hex(6)
    report = f"/tmp/vdi-{token}"
    until = f"END-{token}"
    time.sleep(35)
    while time.monotonic() < deadline:
        keyboard.check_running()
        keyboard.screenshot(None, shot)
        if not painted(shot):
            time.sleep(6)
            continue
        # Both X11 distributions bind Ctrl+Alt+T to their own terminal.
        keys = ("meta_l", "ret") if edition == "hyprbsd" else ("ctrl", "alt", "t")
        keyboard.key(*keys)
        time.sleep(4)
        line(keyboard, "/bin/sh")
        user_probe = (f"echo BEGIN-{token}; id -un; tty; freebsd-version -u; "
                      f"pgrep -U $(id -u) -x {session} && echo SESSION-OK; "
                      "sysctl -n kern.boottime; route -n get default; df -h /; "
                      f"echo {until}")
        line(keyboard, "{ " + user_probe + "; } > " + report)
        # A real terminal ran this command as the desktop user. Read its output
        # through the serial port after su authenticates. No guest network service is needed.
        line(keyboard, f"su root -c 'cat {report} > /dev/ttyu0'")
        time.sleep(2)
        line(keyboard, "CheckOut_TheCrumbs.org")
        time.sleep(4)
        data = serial.read_text(errors="replace").replace("\r", "") if serial.exists() else ""
        match = re.search(rf"BEGIN-{token}\n(.*?)\n{until}", data, re.S)
        if match:
            body = match.group(1)
            if (body.splitlines()[0] != user or not re.search(r"(?m)^/dev/pts/\d+$", body)
                    or f"{version}-RELEASE" not in body or "SESSION-OK" not in body
                    or "10.0.2.2" not in body):
                raise RuntimeError("Unexpected guest session or default route:\n" + body)
            if boot == 1:
                shot.replace(evidence / "desktop.png")
            keyboard.screenshot(None, evidence / f"terminal-{boot}.png")
            return body
        keyboard.screenshot(None, evidence / f"attempt-{boot}.png")
        # Close a trial shell if it accepted input before the desktop was ready.
        keyboard.key("esc")
        time.sleep(8)
    raise TimeoutError(f"No authenticated {session} terminal on boot {boot}. See the screenshots and serial log.")


def main():
    edition, filename, output = sys.argv[1:]
    ram, firmware, _, _, _ = PROFILES[edition]
    evidence = Path(output).resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    serial = evidence / "serial.log"
    disk = Path(filename).resolve(strict=True)
    cpus = os.environ.get("MVM_TEST_CPUS", "2")
    with tempfile.TemporaryDirectory(dir=disk.parent) as scratch:
        with machine(disk, "FreeBSD", ram, Path(scratch), None, evidence,
                     firmware=firmware, graphics="vmsvga", serial=serial) as keyboard:
            first = probe(keyboard, evidence, serial, edition, 1)
            print(first, flush=True)
            line(keyboard, "su root -c '/sbin/shutdown -r now'")
            time.sleep(2)
            line(keyboard, "CheckOut_TheCrumbs.org")
            time.sleep(20)
            second = probe(keyboard, evidence, serial, edition, 2)
            stamps = [re.search(r"sec = (\d+),", record) for record in (first, second)]
            if any(s is None for s in stamps) or stamps[0][1] == stamps[1][1]:
                raise RuntimeError("The guest boot time did not change")
    vbox_version = subprocess.check_output(["VBoxManage", "--version"], text=True).strip()
    (evidence / "verification.txt").write_text(
        f"{disk.name}\nVirtualBox {vbox_version}, {ram} MiB, {cpus} CPU(s), {firmware}, VMSVGA, "
        "128 MiB video, 3D off, USB Tablet, AHCI disk 0, Intel 82540EM NAT.\n\n"
        f"First graphical terminal:\n{first}\n\nAfter a guest-requested reboot:\n{second}\n")
    print((evidence / "verification.txt").read_text(), flush=True)


if __name__ == "__main__":
    main()
