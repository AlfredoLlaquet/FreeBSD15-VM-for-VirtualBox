"""Launch the extracted VDI with Oracle VirtualBox and a disposable byte-for-byte copy."""
import contextlib
import os
from pathlib import Path
import subprocess
import time


def vbox(*args, timeout=90):
    return subprocess.run(["VBoxManage", *map(str, args)], check=True, text=True,
                          capture_output=True, timeout=timeout)


class Keyboard:
    def __init__(self, name):
        self.name = name

    def state(self):
        info = vbox("showvminfo", self.name, "--machinereadable").stdout
        for line in info.splitlines():
            if line.startswith("VMState="):
                return line.partition("=")[2].strip('"')
        raise RuntimeError("VirtualBox did not report the machine state.")

    def check_running(self):
        state = self.state()
        if state in ("stuck", "aborted", "poweroff", "guru_meditation"):
            raise RuntimeError(f"VirtualBox stopped the VM in state {state}. See VBox.log.")

    def wait_for_shutdown(self, seconds=180):
        # A forced power-off in the context manager's cleanup cannot pass this check.
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                state = self.state()
            except subprocess.CalledProcessError as error:
                # The guest can release its console between VirtualBox looking
                # up the machine and reading its state. Read it again after the
                # direct session closes. Only "poweroff" counts as success.
                detail = error.stderr or ""
                releasing_console = ("VBOX_E_INVALID_OBJECT_STATE" in detail or
                                     ("ConsoleWrap" in detail and "The object is not ready" in detail))
                if not releasing_console:
                    raise
                time.sleep(2)
                continue
            if state == "poweroff":
                return
            if state in ("stuck", "aborted", "guru_meditation"):
                raise RuntimeError(f"The guest failed to shut down. VirtualBox reported {state}.")
            time.sleep(2)
        raise TimeoutError("VirtualBox did not report Powered Off after the guest requested shutdown.")

    def key(self, *names):
        codes = {"ret": "1c", "esc": "01", "backspace": "0e", "tab": "0f", "spc": "39", "shift": "2a", "ctrl": "1d", "t": "14",
                 "alt": "38", "meta_l": "e0 5b", "f1": "3b", "f2": "3c", "p": "19", "l": "26",
                 "f": "21", "w": "11", "e": "12", "b": "30", "m": "32"}
        down = [codes[name].split() for name in names]
        up = [s[:-1] + [f"{int(s[-1], 16) + 128:02x}"] for s in reversed(down)]
        vbox("controlvm", self.name, "keyboardputscancode", *[n for group in down + up for n in group])
        time.sleep(0.15)

    def type_text(self, value):
        vbox("controlvm", self.name, "keyboardputstring", value)
        time.sleep(0.2)

    def screenshot(self, unused, destination):
        vbox("controlvm", self.name, "screenshotpng", destination)


@contextlib.contextmanager
def machine(disk, system, memory, temp, port, evidence, *, serial=None):
    # Register only an independent copy. VirtualBox can update the VDI header
    # of even an immutable parent when it first registers a qemu-img export.
    graphics = os.environ.get("MVM_TEST_GRAPHICS", "VMSVGA").lower()
    copy = temp / "desktop-test.vdi"
    subprocess.run(["cp", "--reflink=auto", "--sparse=always", "--", str(disk), str(copy)], check=True)
    name = "MVM-" + system
    os.environ["VBOX_USER_HOME"] = str(temp / "VirtualBox")
    vbox("createvm", "--name", name, "--ostype", system + "_64", "--register",
         "--basefolder", temp / "machines")
    try:
        vbox("modifyvm", name, "--memory", memory, "--cpus", os.environ.get("MVM_TEST_CPUS", "2"), "--ioapic", "on", "--firmware", "bios",
             "--graphicscontroller", graphics, "--vram", "128", "--accelerate-3d", "off",
             "--usb-ohci", "on", "--mouse", "usbtablet", "--nic1", "nat", "--nictype1", "82540EM",
             "--cableconnected1", "on",
             "--boot1", "disk", "--boot2", "none", "--boot3", "none", "--boot4", "none")
        if port is not None:
            vbox("modifyvm", name, "--natpf1", f"check,tcp,127.0.0.1,{port},,22")
        if serial is not None:
            vbox("modifyvm", name, "--uart1", "0x3F8", "4", "--uartmode1", "file", serial)
        vbox("storagectl", name, "--name", "AHCI", "--add", "sata", "--controller", "IntelAhci", "--portcount", "1")
        vbox("storageattach", name, "--storagectl", "AHCI", "--port", "0", "--device", "0",
             "--type", "hdd", "--medium", copy)
        vbox("startvm", name, "--type", "headless")
        yield Keyboard(name)
    except subprocess.CalledProcessError as error:
        raise RuntimeError((error.stderr or error.stdout or str(error)).strip()) from error
    finally:
        subprocess.run(["VBoxManage", "controlvm", name, "poweroff"], capture_output=True)
        logdir = temp / "machines" / name / "Logs"
        if (logdir / "VBox.log").exists():
            (evidence / "VBox.log").write_bytes((logdir / "VBox.log").read_bytes())
        subprocess.run(["VBoxManage", "unregistervm", name], capture_output=True)
