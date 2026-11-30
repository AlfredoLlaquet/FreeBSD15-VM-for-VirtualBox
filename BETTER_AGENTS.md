In this file, the assistant must maintain the change history, record the decisions made, keep an up-to-date map of all repository files explaining their purpose, explain the directives to be followed, and document how new decisions translate into new or updated directives and files. This documentation file can grow as much as convenience requires.

# Maintaining the VirtualBox desktop collection

## Directives and decisions

- Update this record with each repository change. Keep the opening paragraph and the instruction in `AGENTS.md` verbatim.
- Work on the requested branch. The four existing desktop editions start with the official FreeBSD cloud disk. Build the three distribution editions from the named projects’ own media so they retain their desktop, configuration, and release identity.
- The README serves readers in two stages. Above the Nerd Section, explain download, setup, everyday operation, and troubleshooting. In the Nerd Section, explain how the actual disk was built and what the tests establish. Link verified results for the specific edition.
- Put development downloads on a prerelease tied to the development commit. The local setup instructions belong in the README. For these three editions the archive contains only the VDI.

## Repository map

All paths are relative to the root. Each entry in a grouped row has its own purpose.

| File | Purpose |
| --- | --- |
| `AGENTS.md`, `BETTER_AGENTS.md` | Maintenance instruction and its history, decisions, and file map. |
| `README.md`, `LICENSE`, `THIRD-PARTY-NOTICES.txt`, `.gitignore` | Reader and maintainer guide, project license, bundled-software notices, and local build exclusions. |
| `.github/workflows/prepare.yml`, `.github/workflows/release.yml` | Install the four FreeBSD desktops’ packages and verify, archive, and publish their configured disks. |
| `.github/workflows/distributions.yml`, `editions/distributions/media.py` | Fetch and inspect upstream distribution media on development. Verify pinned downloads before using them. |
| `editions/distributions/build.py`, `ghostbsd.sh`, `nomadbsd.sh` (same directory) | Start the disposable FreeBSD helper, install the upstream GhostBSD ZFS snapshot, and complete the native NomadBSD first-run setup on its expanded disk. |
| `editions/distributions/hyprbsd.sh` | Answer the native HyprBSD installer on a temporary CD, check the installed binaries, and export the pool. |
| `.github/workflows/test-distributions.yml`, `editions/distributions/get-disk.sh`, `editions/distributions/verify.py`, `editions/distributions/publish.sh` | Retrieve an edition from a development build, exercise the guest through VirtualBox on two boots, and publish the checked VDI archive. |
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
- **November 30.** Created development from `7e2a039`. Added this directive and file map. Began separate media preparation for HyprBSD, GhostBSD MATE, and NomadBSD Xfce. NomadBSD supplies its own FreeBSD 14.1 base.
- **November 30, disk construction.** Pin the upstream release media and the existing FreeBSD helper by SHA-256. Use a separate target disk for installation. Check the exported sectors and verify the VDI recovered from its archive.
- **November 30, HyprBSD.** The direct installer ISO matched the pinned checksum. The preparation log records the installation stages and supported settings shipped on the selected medium.
- **November 30, HyprBSD installation.** Use the installer and offline package snapshot from the verified upstream ISO. Select the new disk by its build-time serial number and retain the upstream EFI boot layout.
- **November 30, GhostBSD boot.** The install reached the boot-code write. Set the dotted loader tunable directly in `loader.conf`, since `sysrc` accepts shell variable names.
- **November 30, installer boot.** The HyprBSD ISO stores its El Torito loaders outside the file tree. Reuse the original 2,048-byte BIOS loader when mastering the temporary build CD. The final VDI uses the native installer’s EFI partition.
- **November 30, local trial downloads.** Keep only the VDI inside the split download. Check its SHA-256 after extraction, type into the guest’s graphical terminal on two boots, record its session process and boot time, and stage each successful edition as a development prerelease.
- **November 30, documentation directive.** Adopted Alfredo’s revised opening paragraph, including the sentence about the length of this record.
- **November 30, desktop acceptance.** Read the IPv4 route using its absolute path and allow for DHCP after the desktop starts. Test HyprBSD's native sign-in, then inspect the devices and compositor from a virtual console if it fails. A console-only result excludes that edition from the project.
- **November 30, NomadBSD CPU count.** The two-CPU nested host stopped with a VirtualBox ring-0 assertion. The one-CPU boot reached the official Xfce desktop and answered from a graphical terminal as `nomad`. Use one CPU for this disk’s full verification.
- **November 30, GhostBSD first display.** The native X11 hardware detector runs before LightDM. Wait for a graphically painted screen and tolerate the short interval without a framebuffer while the monitor changes modes.
