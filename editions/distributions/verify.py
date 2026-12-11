"""Exercise the extracted VDI with the same disk, display, and keyboard as a local VM."""
from pathlib import Path
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time

from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vbox import machine

# Login, installed user process, and FreeBSD base.
PROFILES = {
    "ghostbsd": ("desktop", "mate-panel", "15.1"),
    "nomadbsd": ("nomad", "xfce4-panel", "14.1"),
    "hellosystem": ("desktop", "Filer", "13.1"),
}


def line(keyboard, text):
    keyboard.type_text(text)
    keyboard.key("ret")
    time.sleep(0.8)


def painted(path):
    with Image.open(path) as image:
        pixels = image.convert("RGB").resize((160, 120), Image.Resampling.NEAREST)
        colors = pixels.getcolors(20000)
        return len(colors) > 128 and sum(count for count, rgb in colors if max(rgb) - min(rgb) > 24) > 190


def capture(keyboard, destination):
    # The monitor can temporarily have no framebuffer when Xorg changes modes.
    for attempt in range(12):
        try:
            keyboard.screenshot(None, destination)
            return
        except subprocess.CalledProcessError as error:
            if "TakeScreenShotToArray" not in (error.stderr or "") or attempt == 11:
                raise
            keyboard.check_running()
            time.sleep(2)


def report(keyboard, serial, commands, seconds=6):
    token = secrets.token_hex(6)
    path = f"/tmp/vdi-{token}"
    line(keyboard, f"echo BEGIN-{token} > {path}")
    for command in commands:
        line(keyboard, "{ " + command + f"; }} >> {path} 2>&1")
    line(keyboard, f"echo END-{token} >> {path}")
    line(keyboard, f"su root -c 'cat {path} > /dev/cuau0'")
    time.sleep(2)
    line(keyboard, "CheckOut_TheCrumbs.org")
    for _ in range(seconds):
        data = serial.read_text(errors="replace").replace("\r", "") if serial.exists() else ""
        match = re.search(rf"BEGIN-{token}\n(.*?)\nEND-{token}", data, re.S)
        if match:
            return match.group(1)
        time.sleep(1)
    return ""


def probe(keyboard, evidence, serial, edition, boot):
    user, session, version = PROFILES[edition]
    shot = evidence / f"screen-{boot}.png"
    deadline = time.monotonic() + 540
    time.sleep(45)
    while time.monotonic() < deadline:
        keyboard.check_running()
        capture(keyboard, shot)
        if not painted(shot):
            time.sleep(6)
            continue
        if edition == "hellosystem":
            # Filer's Open Terminal command uses the physical left Alt key on a PC.
            keyboard.key("alt", "t")
        else:
            keyboard.key("ctrl", "alt", "t")
        time.sleep(4)
        line(keyboard, "/bin/sh")
        commands = [
            f"id -un; tty; freebsd-version -u; pgrep -U $(id -u) -x {session} && echo SESSION-OK",
            "/sbin/sysctl -n kern.boottime; /sbin/ifconfig -a; /sbin/route -n get -inet default; df -h /",
        ]
        if edition == "hellosystem":
            commands.append("pgrep -U $(id -u) -x Menu && pgrep -U $(id -u) -x kwin_x11 "
                            "&& echo MENU-AND-WM-OK; cat /etc/os-release")
        info = report(keyboard, serial, commands)
        if info:
            if (info.splitlines()[0] != user or not re.search(r"(?m)^/dev/pts/\d+$", info)
                    or f"{version}-RELEASE" not in info or "SESSION-OK" not in info
                    or (edition == "hellosystem" and "MENU-AND-WM-OK" not in info)):
                raise RuntimeError("Unexpected guest session:\n" + info)
            for _ in range(6):
                if re.search(r"gateway:\s+10\.0\.2\.2\b", info):
                    break
                print("Waiting for the guest's IPv4 default route.\n" + info, flush=True)
                time.sleep(10)
                info = report(keyboard, serial, commands)
            else:
                raise RuntimeError("The guest has no verified IPv4 default route:\n" + info)
            if boot == 1:
                shot.replace(evidence / "desktop.png")
                # This command reads the installed package database without refreshing it.
                # A long list needs more time to travel over the guest serial port.
                inventory = report(keyboard, serial, [
                    "/usr/local/sbin/pkg query '%n-%v' && echo INVENTORY-COMPLETE"
                ], seconds=180)
                entries = inventory.splitlines()
                if len(entries) < 2 or entries[-1] != "INVENTORY-COMPLETE":
                    raise RuntimeError("The installed package list is incomplete: " + inventory[-500:])
                (evidence / "PACKAGES.txt").write_text("\n".join(sorted(entries[:-1])) + "\n")
            line(keyboard, "clear; id -un; tty; freebsd-version -u; /sbin/route -n get -inet default")
            capture(keyboard, evidence / ("terminal.png" if boot == 1 else "terminal-2.png"))
            return info
        capture(keyboard, evidence / f"attempt-{boot}.png")
        keyboard.key("esc")
        time.sleep(6)
    raise TimeoutError(f"No authenticated {session} terminal on boot {boot}. See the screenshots and serial log.")


def main():
    edition, filename, output, ram = sys.argv[1:]
    evidence = Path(output).resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    serial = evidence / "serial.log"
    disk = Path(filename).resolve(strict=True)
    cpus = os.environ.get("MVM_TEST_CPUS", "2")
    with tempfile.TemporaryDirectory(dir=disk.parent) as scratch:
        with machine(disk, "FreeBSD", ram, Path(scratch), None, evidence,
                     serial=serial) as keyboard:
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
            line(keyboard, "su root -c '/sbin/shutdown -p now'")
            time.sleep(2)
            line(keyboard, "CheckOut_TheCrumbs.org")
            keyboard.wait_for_shutdown()
    vbox_version = subprocess.check_output(["VBoxManage", "--version"], text=True).strip()
    (evidence / "verification.txt").write_text(
        f"{disk.name}\nVirtualBox {vbox_version} used {ram} MB of memory and "
        f"{cpus} virtual processor{'s' if cpus != '1' else ''}.\n\n"
        f"First graphical terminal:\n{first}\n\nAfter a guest-requested reboot:\n{second}\n"
        "The guest ran shutdown -p now. VirtualBox then reported Powered Off.\n")
    print((evidence / "verification.txt").read_text(), flush=True)


if __name__ == "__main__":
    main()
