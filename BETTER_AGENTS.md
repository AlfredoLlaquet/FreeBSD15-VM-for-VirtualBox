In this file, the agents must maintain the change history, record the decisions made, keep an up-to-date map of all repository files explaining their purpose, explain the directives to be followed, and document how new decisions translate into new or updated directives and files. This documentation file can grow as much as convenience requires.

# Maintaining the VirtualBox desktop collection

## Directives and decisions

- Update this record with each repository change. Keep the opening paragraph and the instruction in `AGENTS.md` verbatim.
- Work on the requested branch. The four existing desktop editions start with the official FreeBSD cloud disk. Build GhostBSD, NomadBSD, and helloSystem from the named projects’ own media so they retain their desktop, configuration, and release identity.
- The README serves readers in two stages. Above the Nerd Section, explain download, setup, everyday operation, and troubleshooting. In the Nerd Section, explain how the actual disk was built and what the tests establish. Link verified results for the specific edition.
- Put development downloads on a prerelease tied to the development commit. The local setup instructions belong in the README. Each distribution archive contains only its VDI.

## Repository map

All paths are relative to the root. Each entry in a grouped row has its own purpose.

| File | Purpose |
| --- | --- |
| `AGENTS.md`, `BETTER_AGENTS.md` | Maintenance instruction and its history, decisions, and file map. |
| `README.md`, `LICENSE`, `THIRD-PARTY-NOTICES.txt`, `.gitignore` | Reader and maintainer guide, project license, bundled-software notices, and local build exclusions. |
| `.github/workflows/prepare.yml`, `.github/workflows/release.yml` | Install the four FreeBSD desktops’ packages and verify, archive, and publish their configured disks. |
| `.github/workflows/distributions.yml`, `editions/distributions/media.py` | Fetch and inspect upstream distribution media on development. Verify pinned downloads before using them. |
| `editions/distributions/build.py`, `ghostbsd.sh`, `nomadbsd.sh` (same directory) | Run guest installation and export a standalone VDI. The two shell scripts install the upstream GhostBSD ZFS snapshot and complete the native NomadBSD first-run setup, respectively. |
| `editions/distributions/hellosystem.sh` | Use helloSystem’s live boot hook and native ZFS installer, then set up the local trial account and US English preferences. |
| `.github/workflows/test-distributions.yml`, `editions/distributions/get-disk.sh`, `editions/distributions/verify.py`, `editions/distributions/publish.sh` | Retrieve an edition from a development build, exercise the guest through VirtualBox on two boots, and publish the checked VDI archive. |
| `docs/screenshots/ghostbsd.png`, `docs/screenshots/nomadbsd.png`, `docs/screenshots/hellosystem.png` | Actual VirtualBox monitor captures of GhostBSD MATE, NomadBSD Xfce, and helloSystem, shown in the README. |
| `editions/checkpoint.py`, `editions/get-checkpoint.sh`, `editions/export.py` | Build the base FreeBSD package checkpoint, retrieve its checked artifact, and provision and convert an overlay to VDI. |
| `editions/host.sh`, `editions/vbox-host.sh` | Install host build tools and the pinned Oracle VirtualBox package. |
| `editions/emulator.py`, `editions/vbox.py`, `editions/remote.py` | Start QEMU, start a VirtualBox test copy, and provide guest SSH, keyboard, and monitor operations. |
| `editions/check.py`, `editions/verify-desktop.sh`, `editions/focus.c` | Exercise the installed desktop, handle a known nested-host assertion, and focus a guest X11 window for keyboard tests. |
| `editions/instructions.py`, `editions/package.sh`, `editions/publish.sh` | Generate the four original editions’ guides, check their split archives, and verify uploaded assets before release. |
| `guest/packages.sh`, `guest/provision.sh`, `guest/gdm.sh`, `guest/greeter.sh`, `guest/plasma-session.sh` | Install packages, configure the guest, set up GDM, configure xdm, and launch Plasma X11. |
| `guest/cwm/KEYS.txt`, `guest/cwm/install.sh` | Keyboard reference and installer for the custom cwm desktop. |
| `guest/cwm/bin/mvm-cwm-session`, `mvm-keys`, `mvm-launch`, `mvm-screenshot` (same directory) | Start the session, show the key guide, launch an application, and capture a screenshot. |
| `guest/cwm/home/.Xresources`, `.cwmrc`, `.gtkrc-2.0` (same directory) | X resource defaults, cwm key bindings and window rules, and GTK 2 appearance. |
| Under `guest/cwm/home/.config/`: `conky/conky.conf`, `dunst/dunstrc`, `picom/picom.conf`, `tint2/tint2rc` | System monitor, notifications, compositing, and panel configuration, respectively. |
| Under the same directory: `gtk-3.0/settings.ini`, `gtk-4.0/settings.ini`, `qt6ct/qt6ct.conf`, `zathura/zathurarc` | Toolkit appearance for GTK 3, GTK 4, and Qt 6, followed by PDF viewer settings. |

## Change history

- **November 27, 2026.** Added the FreeBSD 15.1 Xfce, GNOME, Plasma, and cwm builds. Successive changes refined first boot, graphical login and terminal tests, checkpoint selection, CPU and memory verification, and archive publication.
- **November 28–29.** Added release screenshots and clarified VirtualBox storage, screen blanking, graphics controller selection, and paused boots.
- **November 30.** Created development from `7e2a039`. Added this directive and file map. Began separate media preparation for the candidate distributions. NomadBSD supplies its own FreeBSD 14.1 base.
- **November 30, disk construction.** Pin the upstream release media and the existing FreeBSD helper by SHA-256. Use a separate target disk for installation. Check the exported sectors and verify the VDI recovered from its archive.
- **November 30, GhostBSD boot.** The install reached the boot-code write. Set the dotted loader tunable directly in `loader.conf`, since `sysrc` accepts shell variable names.
- **November 30, local trial downloads.** Keep only the VDI inside the split download. Check its SHA-256 after extraction, type into the guest’s graphical terminal on two boots, record its session process and boot time, and stage each successful edition as a development prerelease.
- **November 30, documentation directive.** Adopted Alfredo’s revised opening paragraph, including the sentence about the length of this record.
- **November 30, desktop acceptance.** Read the IPv4 route using its absolute path and allow for DHCP after the desktop starts. A distribution must reach its native graphical desktop to qualify.
- **November 30, NomadBSD CPU count.** The two-CPU nested host stopped with a VirtualBox ring-0 assertion. The one-CPU boot reached the official Xfce desktop and answered from a graphical terminal as `nomad`. Use one CPU for this disk’s full verification.
- **November 30, GhostBSD first display.** The native X11 hardware detector runs before LightDM. Wait for a graphically painted screen and tolerate the short interval without a framebuffer while the monitor changes modes.
- **November 30, edition selection.** Removed the console-only candidate after its native graphical session failed to appear in VirtualBox. Publish the usable GhostBSD and NomadBSD disks. Offer the identical VDI as a single file for a local trial and in numbered public release parts for long-term download.
- **November 30, GhostBSD video.** The live hardware detector removes the VESA package on VirtualBox. Prepared a fixed VESA configuration while the native driver trial was running. The excluded build’s temporary disk was removed from the project’s download storage.
- **November 30, verified native desktops.** The original GhostBSD disk reached MATE, opened its terminal and rebooted successfully with the upstream hardware detector. Retained that configuration and retired the unused VESA trial. NomadBSD reached Xfce twice on one CPU. Provide the raw verified VDI before staging the public archive. A release on development records the exact installation and verification runs.
- **November 30, handoff.** Updated the README's edition chooser, local setup, sign-in, troubleshooting, and Nerd Section. Added the two guest screenshots. Verified GhostBSD on 8 GiB with two CPUs and NomadBSD on 4 GiB with one CPU, each across a guest-requested reboot. The direct VDI downloads use the same bytes as the two-part public archives.
- **November 30, helloSystem installation.** Added the upstream stable 0.8.1 build 0H324 as a candidate. Its ISO carries FreeBSD 13.1. Use the native installer and require its Filer, Menu, graphical terminal, network, and a second boot before listing the disk for download.
- **November 30, installer USB.** The native live hook found the FAT volume but requested write access when mounting it. Present the temporary installer settings through a disposable writable overlay.
- **November 30, helloSystem graphical login and download.** The native installer carried over the live system’s disabled SLiM service. Enable it on the installed disk and exercise Filer’s Open Terminal command using the PC keyboard’s left Alt key. Also offer a raw public VDI when it fits GitHub’s limit of 2 GiB per release asset. Check its uploaded length and digest alongside the archive.
- **November 30, helloSystem window manager.** With 3D off, the release’s LLVM renderer aborted KWin on an emulated display while Filer still drew the wallpaper. Disabling compositing restored the native menu bar, window manager, and QTerminal. Record and require the signed-in user’s `kwin_x11`, `Filer`, and `Menu` processes on both VirtualBox boots.
- **November 30, verified helloSystem handoff.** The 0H324 disk booted twice in VirtualBox 7.2.22 with 4 GiB and two CPUs. On each boot Filer opened QTerminal as `desktop`, KWin and Menu were running, and DHCP supplied the NAT route. Published the 1,818,427,904-byte VDI and its single-volume archive. Updated the README’s chooser, setup, sign-in, daily use, and Nerd Section, added the actual VirtualBox desktop capture, and credited the upstream release in the third-party notices.

## December 11, 2026 — Test the existing disks before packaging them

Use the original release files and verify their SHA-256 checksums. Test only a disposable copy with the settings readers will enter in VirtualBox. Keep the results and the unchanged disk's SHA-256 checksum together so a different disk cannot inherit the report.

- `.github/workflows/repackage.yml` runs the requested checks on development.
- `collection/editions.json` lists the original download, checksums and hardware settings for each desktop.
- `collection/refresh.py` authenticates the download and compares the disk before and after the test.
- `collection/verify.sh` selects the appropriate VirtualBox checks, runs them and checks the results.

The final test asks the guest to shut down after the second boot and waits for VirtualBox to report Powered Off. A host-side power cut does not satisfy this check. See `editions/vbox.py`, `editions/check.py` and `editions/distributions/verify.py`.
