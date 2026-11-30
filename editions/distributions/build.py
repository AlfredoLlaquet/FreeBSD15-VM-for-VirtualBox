"""Install the upstream distribution into a fresh 48 GiB disk and export a standalone VDI."""
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from checkpoint import IMAGE, SHA256, SOURCE

NOMAD_RAW = "b8258ec684eef937ed39f0db33c9b88749f05b67a32b9b1d3420d0bd2082f9ce"


def run(*command, **kwargs):
    return subprocess.run(list(map(str, command)), check=True, **kwargs)


def check_digest(path, digest):
    run("sha256sum", "-c", "-", input=f"{digest}  {path}\n", text=True)


def emulated_boot(system, work, log_name, *, second_disk=None, media=None, seed=None, install_cd=False):
    args = ["qemu-system-x86_64", "-machine", "pc,accel=kvm:tcg", "-cpu", "max", "-smp", "2",
            "-m", "6144", "-display", "none", "-vga", "std", "-monitor", "none", "-no-reboot",
            "-nic", "user,model=e1000", "-device", "ich9-ahci,id=sata",
            "-drive", f"if=none,id=os,file={system},format=qcow2",
            "-device", ("ide-hd,bus=sata.0,drive=os,serial=VMTargetDisk" if install_cd else
                        "ide-hd,bus=sata.0,drive=os,bootindex=1"), "-serial", "stdio"]
    if second_disk:
        args += ["-drive", f"if=none,id=target,file={second_disk},format=qcow2",
                 "-device", "ide-hd,bus=sata.1,drive=target,serial=VMTargetDisk"]
    if media:
        args += ["-drive", f"if=none,id=media,file={media},format=raw,media=cdrom,readonly=on",
                 "-device", "ide-cd,bus=sata.2,drive=media" + (",bootindex=1" if install_cd else "")]
    if seed:
        args += ["-drive", f"if=none,id=seed,file={seed},format=raw,media=cdrom,readonly=on",
                 "-device", "ide-cd,bus=ide.1,drive=seed"]
    log = work / f"{log_name}.log"
    with log.open("wb") as serial, subprocess.Popen(args, stdin=subprocess.DEVNULL,
                                                    stdout=serial, stderr=subprocess.STDOUT) as vm:
        try:
            deadline = time.monotonic() + 1500
            while vm.poll() is None:
                if time.monotonic() > deadline:
                    raise TimeoutError(f"Guest stage timed out. See {log}")
                time.sleep(5)
        finally:
            if vm.poll() is None:
                vm.kill()
                vm.wait()
            lines = log.read_bytes().replace(b"\r", b"\n").decode(errors="replace").splitlines()
            print("\n".join(lines[-28:]), flush=True)
    if vm.returncode or "VDI_STAGE=0" not in lines:
        raise RuntimeError(f"Guest did not finish {log_name} successfully")


def install_with_helper(edition, media, work, target):
    script = (HERE / f"{edition}.sh").read_text()
    cloud = work / IMAGE
    run("curl", "-fsSL", "--retry", "3", "--proto", "=https", "--proto-redir", "=https",
        "-o", cloud, SOURCE + IMAGE)
    check_digest(cloud, SHA256)
    helper = work / "helper.qcow2"
    with helper.open("xb") as stream:
        run("xz", "-dc", cloud, stdout=stream)
    cloud.unlink()
    seed = work / "seed"
    seed.mkdir()
    (seed / "meta-data").write_text(f"instance-id: build-{edition}\nlocal-hostname: vm-builder\n")
    (seed / "user-data").write_text("#!/bin/sh\nexec >/dev/ttyu0 2>&1\n(\n" + script +
                                    "\n)\nstatus=$?\necho VDI_STAGE=$status\nsync\n/sbin/shutdown -p now\n")
    iso = work / "seed.iso"
    run("genisoimage", "-quiet", "-V", "cidata", "-J", "-r", "-o", iso, seed)
    emulated_boot(helper, work, "install", second_disk=target,
                  media=None if edition == "nomadbsd" else media, seed=iso)
    helper.unlink()


def main():
    edition, media_path, out_path = sys.argv[1:]
    media, out = Path(media_path).resolve(strict=True), Path(out_path).resolve()
    work = out.parent / "installation"
    work.mkdir()
    target = work / "target.qcow2"
    if out.exists():
        raise FileExistsError(out)
    if edition == "nomadbsd":
        raw = work / "upstream.img"
        with raw.open("xb") as stream:
            run("xz", "--format=lzma", "-dc", media, stdout=stream)
        check_digest(raw, NOMAD_RAW)
        run("qemu-img", "convert", "-f", "raw", "-O", "qcow2", raw, target)
        run("qemu-img", "compare", "-f", "raw", "-F", "qcow2", raw, target)
        raw.unlink()
        run("qemu-img", "resize", target, "48G")
    else:
        run("qemu-img", "create", "-f", "qcow2", target, "48G")
    if edition == "hyprbsd":
        # FreeBSD makefs stores its El Torito image outside the ISO file tree.
        # Register the original BIOS loader explicitly on our temporary CD.
        installer = work / "installer.iso"
        cdboot = work / "cdboot.img"
        with cdboot.open("xb") as bootcode:
            run("7z", "x", "-so", media, "[BOOT]/1-Boot-NoEmul.img", stdout=bootcode)
        if cdboot.stat().st_size != 2048:
            raise ValueError("Unexpected HyprBSD BIOS boot-image size")
        run("xorriso", "-indev", media, "-outdev", installer, "-boot_image", "any", "discard",
            "-map", cdboot, "/boot/vm-cdboot", "-boot_image", "any", "bin_path=/boot/vm-cdboot",
            "-boot_image", "any", "load_size=2048", "-map", HERE / "hyprbsd.sh", "/etc/rc.local",
            "-chmod", "0755", "/etc/rc.local", "--")
        emulated_boot(target, work, "install", media=installer, install_cd=True)
        installer.unlink()
    else:
        install_with_helper(edition, media, work, target)
    if edition == "nomadbsd":
        emulated_boot(target, work, "first-boot")
    run("qemu-img", "check", "-q", target)
    exported = work / "standalone.vdi"
    run("qemu-img", "convert", "-O", "vdi", target, exported)
    run("qemu-img", "compare", "-f", "qcow2", "-F", "vdi", target, exported)
    exported.rename(out)
    target.unlink()


if __name__ == "__main__":
    main()
