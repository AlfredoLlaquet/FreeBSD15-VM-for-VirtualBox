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


def screen_text(path):
    return subprocess.run(["tesseract", str(path), "stdout", "--psm", "11"],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, check=True).stdout


def report(keyboard, serial, commands):
    token = secrets.token_hex(6)
    path = f"/tmp/vdi-{token}"
    line(keyboard, f"echo BEGIN-{token} > {path}")
    for command in commands:
        line(keyboard, "{ " + command + f"; }} >> {path} 2>&1")
    line(keyboard, f"echo END-{token} >> {path}")
    line(keyboard, f"su root -c 'cat {path} > /dev/cuau0'")
    time.sleep(2)
    line(keyboard, "CheckOut_TheCrumbs.org")
    for _ in range(6):
        data = serial.read_text(errors="replace").replace("\r", "") if serial.exists() else ""
        match = re.search(rf"BEGIN-{token}\n(.*?)\nEND-{token}", data, re.S)
        if match:
            return match.group(1)
        time.sleep(1)
    return ""


def inspect_hyprland_console(keyboard, evidence, serial):
    """Keep evidence of an installed system whose native session did not open."""
    shot = evidence / "console.png"
    expires = time.monotonic() + 100
    while time.monotonic() < expires:
        keyboard.key("ctrl", "alt", "f2")
        time.sleep(3)
        capture(keyboard, shot)
        if "login" in screen_text(shot).lower():
            break
        time.sleep(3)
    else:
        raise RuntimeError("Could not identify a HyprBSD virtual console. See the monitor screenshots.")
    line(keyboard, "desktop")
    time.sleep(1)
    line(keyboard, "OpenSesame")
    time.sleep(2)
    line(keyboard, "/bin/sh")
    # Run a compositor attempt as the regular user on a real VT, using the installed packages.
    line(keyboard, 'export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-$(mktemp -d /tmp/hypr-test.XXXXXX)}')
    line(keyboard, "ulimit -c 0")
    line(keyboard, "timeout 14 /usr/local/bin/Hyprland >/tmp/hypr-native.log 2>&1")
    time.sleep(16)
    info = report(keyboard, serial, [
        "id -un; tty; freebsd-version -u; pkg info -e hyprland && pkg query '%n-%v' hyprland; command -v hyprbsd",
        "ls -ld /dev/dri /dev/dri/*; pciconf -lv | grep -A4 '^vgapci'; ls /usr/local/share/wayland-sessions",
        "pgrep -laf 'sddm|Hyprland|Xorg'; tail -25 /tmp/hypr-native.log",
        "tail -16 /var/log/sddm.log; /sbin/route -n get default",
    ])
    (evidence / "console.txt").write_text(info + "\n")
    print(info, flush=True)
    if not re.match(r"desktop\n/dev/ttyv[0-9a-f]+\n15\.1-RELEASE", info):
        raise RuntimeError("Could not verify the HyprBSD console login. See the test copy's monitor and serial record.")
    raise RuntimeError("HyprBSD booted to a working console. Its installed Hyprland session did not open in VirtualBox.")


def probe(keyboard, evidence, serial, edition, boot):
    _, _, user, session, version = PROFILES[edition]
    shot = evidence / f"screen-{boot}.png"
    hyprland = edition == "hyprbsd"
    deadline = time.monotonic() + (165 if hyprland else 540)
    time.sleep(45)
    last_login = 0
    while time.monotonic() < deadline:
        keyboard.check_running()
        capture(keyboard, shot)
        if not painted(shot):
            time.sleep(6)
            continue
        if hyprland and time.monotonic() - last_login > 45:
            words = screen_text(shot).lower()
            if "login:" in words:
                break
            if any(word in words for word in ("desktop", "password", "log in", "sddm")):
                capture(keyboard, evidence / "before-login.png")
                line(keyboard, "OpenSesame")
                time.sleep(9)
                last_login = time.monotonic()
        if hyprland:
            keyboard.key("meta_l", "ret")
        else:
            keyboard.key("ctrl", "alt", "t")
        time.sleep(4)
        line(keyboard, "/bin/sh")
        commands = [
            f"id -un; tty; freebsd-version -u; pgrep -U $(id -u) -x {session} && echo SESSION-OK",
            "/sbin/sysctl -n kern.boottime; /sbin/ifconfig -a; /sbin/route -n get -inet default; df -h /",
        ]
        info = report(keyboard, serial, commands)
        if info:
            if (info.splitlines()[0] != user or not re.search(r"(?m)^/dev/pts/\d+$", info)
                    or f"{version}-RELEASE" not in info or "SESSION-OK" not in info):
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
            capture(keyboard, evidence / f"terminal-{boot}.png")
            return info
        capture(keyboard, evidence / f"attempt-{boot}.png")
        keyboard.key("esc")
        time.sleep(6)
    if hyprland:
        inspect_hyprland_console(keyboard, evidence, serial)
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
