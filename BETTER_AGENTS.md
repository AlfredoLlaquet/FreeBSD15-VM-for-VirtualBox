In this file, the agents must maintain the change history, record the decisions made, keep an up-to-date map of all repository files explaining their purpose, explain the directives to be followed, and document how new decisions translate into new or updated directives and files. This documentation file can grow as much as convenience requires.

# Maintaining the VirtualBox desktop collection


## Before launching GitHub Actions

The coordinator must first collect every participant’s current changes, commit and push them to GitHub, and confirm the remote branch contains them. Keep one current recovery section in this file. Before launch, record what is complete, what remains, any unresolved problem, the tests to run and the next step. Add the run number as soon as GitHub assigns it. A successor must be able to resume from the repository. Use documentation-only commits for status updates and rerun only the affected jobs.

## Directives and decisions

- Update this record with each repository change. Keep the opening paragraph and the instruction in `AGENTS.md` verbatim.
- Work on the requested branch. The four existing desktop editions start with the official FreeBSD cloud disk. Build GhostBSD, NomadBSD, and helloSystem from the named projects’ own media so they retain their desktop, configuration, and release identity.
- The README serves readers in two stages. Above the Nerd Section, explain download, setup, everyday operation, and troubleshooting. In the Nerd Section, explain how the actual disk was built and what the tests establish. Link verified results for the specific edition.
- Treat the upstream projects as read-only. Read their documentation and download their published software. Keep all changes and discussions in Alfredo’s repositories.
- Use the same section order, download columns and wording for common tasks as the OpenBSD and Other BSD collections. Give settings in VirtualBox’s own units. List Base Memory in MB and the processor count together. Explain each click in order, and distinguish automatic sign-in from a password prompt.
- Read the hardware settings in `collection/editions.json` for both the test and the printed guide. Correct either side of any discrepancy before publishing. Keep the disk, `START-HERE.txt`, `SHA256SUMS`, `IMAGE-INFO.txt`, `LICENSE`, and `THIRD-PARTY-NOTICES.txt` together in every ZIP download. When a ZIP needs several parts, keep the numbered files and the final `.zip` together. Extract the `.zip` file. Publish no separate VDI or trial link.
- When the instructions change, start from each existing disk and compare its SHA-256 before and after packaging. Run VirtualBox only on independent copies. A change to an approved disk needs a separate decision.
- Test and publish development downloads as prereleases tied to the development commit. Leave existing release files in place during review. At promotion, remove obsolete standalone VDI downloads and check that all new links point to verified archives. Update `development` before fast-forwarding `main`, and promote only at Alfredo’s request.
- At the same promotion, review both old helloSystem prereleases, `development-hellosystem-46482003026-1` and `development-hellosystem-46481117684-1`. Each includes a separate `helloSystem-0.8.1-0H324-amd64.vdi`. Only the uncompressed copies need to be removed. Remove any remaining single-disk Actions downloads and check that all download links in the promoted README still work.
- A documentation edit must never start a fresh guest installation. Run the package preparation and desktop release workflows manually. On development, an explicit `[build disks]` or `[verify disks]` in a commit affecting the corresponding distribution scripts also requests that job.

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
| `.github/workflows/test-distributions.yml`, `editions/distributions/get-disk.sh`, `editions/distributions/verify.py` | Coordinate distribution testing and publication, fetch a checked installation from the same branch, and exercise each graphical terminal across two boots. |
| `.github/workflows/repackage.yml`, `.github/workflows/release-zips.yml`, `collection/refresh.py` | Test selected disks. Recover the recorded test results before creating development ZIP releases. Both jobs use the Python script to fetch and verify the original disks without installing any software in the guest. |
| `collection/editions.json`, `collection/guide.py` | Record hardware settings, source releases and archive checksums for all seven editions. Generate each disk’s printable instructions. |
| `collection/verify.sh`, `collection/package.sh`, `collection/publish.sh` | Test a separate copy in VirtualBox, assemble and check the six files in the download, and verify uploaded files before making the release available. |
| `collection/audit.py` | Download the public ZIP and its checksum list, verify all six entries, and compare the extracted VDI with the disk that passed its VirtualBox test. |
| `collection/original-disks.json`, `collection/update_readme.py` | Preserve each original VDI’s filename and SHA-256 checksum. Update the README’s sizes and download links only after matching them to a successful public download check for that disk. |
| `collection/MakeSplitZip.java` | Write standard split ZIP64 archives directly with Apache Commons Compress, including disks whose compressed data exceeds 4 GiB. |
| `docs/screenshots/ghostbsd.png`, `docs/screenshots/nomadbsd.png`, `docs/screenshots/hellosystem.png` | Original GhostBSD MATE, NomadBSD Xfce, and helloSystem test screenshots. The README now links to the screenshot for each release. |
| `editions/checkpoint.py`, `editions/get-checkpoint.sh`, `editions/export.py` | Build the base FreeBSD package checkpoint, retrieve its checked artifact, and provision and convert an overlay to VDI. |
| `editions/host.sh`, `editions/vbox-host.sh` | Install host build tools and the pinned Oracle VirtualBox package. |
| `editions/emulator.py`, `editions/vbox.py`, `editions/remote.py` | Start QEMU, start a VirtualBox test copy, and provide guest SSH, keyboard, and monitor operations. |
| `editions/check.py`, `editions/focus.c` | Exercise the four installed FreeBSD desktops and focus a guest X11 window for keyboard tests. |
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
- **December 11, 2026. Test the existing disks before packaging them.** Added the seven original download identities to `collection/editions.json`. The first run of the new verification workflow at `d36896c` checks each original archive, starts a copy of the extracted VDI, and stores the settings, verification report and SHA-256 checksum together so a different disk cannot inherit the result.
- **December 11, 2026. A common download for all seven editions.** Alfredo ended the separate trial policy for the three distributions. This supersedes the November 30 decisions to offer direct VDIs or distribute archives containing only a disk. Both build paths now use the same instructions, ZIP packaging, and publication scripts in `collection/`. The distribution build also transfers all six files in a temporary ZIP between jobs. The repackage workflow checks existing disks without installing any guest software. It leaves the original release assets available during review.
- **December 11, 2026. Verification and instructions.** The previous VirtualBox test of the four original editions defaulted to VBoxVGA while the README specified VMSVGA. The verification script now reads the same hardware settings as the guide. It retries the known VirtualBox device lock failure on a fresh copy without changing the processor count. The three distributions now report their package lists and show a terminal in addition to the desktop. Their automatic logins need no sign-in screenshot. The full tests issue a guest shutdown after the second boot and wait for VirtualBox Manager’s Powered Off state before host cleanup. An aborted guest fails the test. The new README separates creation, settings, startup, passwords, shutdown, and troubleshooting. The repository instructions now use the opening paragraph in Alfredo’s current directive.

- **December 11, 2026. Verify what readers download.** Fresh installations and repackaged disks must also pass the public download check. It fetches every ZIP part without signing in, checks the six filenames, verifies the guide against its copy on the release page, does the same for the disk information and compares the extracted VDI with the recorded SHA-256. For repackaged disks the comparison uses the checksum collected by the independent VirtualBox job.

- **December 11, 2026. Reading the final power state.** The NomadBSD shutdown test reached the point where VirtualBox was releasing the old console. A simultaneous state query returned `VBOX_E_INVALID_OBJECT_STATE`. The same VirtualBox host also reported that its console object was not ready during the OpenBSD collection’s shutdown test. The verifier now waits and asks for the state again in either case. Other errors still fail, and only an explicit Powered Off result passes.

- `docs/virtualbox/choose-existing-disk.png` — Show the existing-disk option and Finish button in the real VirtualBox wizard.
- `docs/virtualbox/disk-on-sata-port-0.png` — Show the selected disk on the SATA controller and its port.
- `docs/verification.md` — Record the independent settings walkthrough and compressed download checks.

`collection/reserve-tag.sh` reserves each prerelease tag on development before obtaining the disk for packaging. If the branch has advanced, only documentation changes are allowed between the run and its tag.

## December 11, 2026 — Recovery checkpoint for the desktop collection

Keep work and releases on `development`. Never alter `main` or its downloads until Alfredo authorizes promotion. All seven desktops passed startup, graphical use, reboot and shutdown. Six ZIPs passed the public download audit. The original Plasma VDI is intact, but its three-part ZIP produced a ZIP64 header warning and GitHub refused to create the release tag after the branch advanced. Preserve the existing successful Plasma test; only packaging and publication need repeating. The new writer passed a three-volume test with a 4,400,671,390-byte compressed entry and no header warnings. The next packaging job reserves its tag before downloading the disk. Package Plasma only using its successful shutdown test.

The next run uses saved revision `29bc164d92b8`. Package the verified Plasma disk. The guest itself needs no new test.

| Task | Run |
| --- | --- |
| Original two-boot checks (all passed) | [48837072648](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/48837072648) |
| Guest shutdown tests | [48838134043](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/48838134043) |
| Targeted shutdown retry | [48839821684](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/48839821684) |
| ZIP creation and anonymous download audit | [48839505945](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/48839505945) |
| ZIP audit for the targeted retry | [48840488263](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/48840488263) |
| Plasma ZIP64 publication and public download | [48843996866](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/48843996866) |

**How to resume.** Check the individual edition jobs in the table. Preserve successful results. For an unfinished edition, use the job log and diagnostics before repeating a test. Test copies only. Never rebuild a guest to change packaging. An edition is ready when the release job downloads its public ZIP and matches the original disk checksum. Run `python3 collection/update_readme.py AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox` to fill verified links and sizes in the README. Review the diff on development. The working checklist is the download table and [independent verification record](docs/verification.md).

Original download checksums and hardware settings are in `collection/editions.json`. The enduring VDI identities are in `collection/original-disks.json`. Successful proof artifacts live on GitHub Actions for 30 days. After that, the same source disks can be retested without reinstalling.
