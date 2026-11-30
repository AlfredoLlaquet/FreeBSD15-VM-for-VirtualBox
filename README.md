# FreeBSD desktops for VirtualBox

Choose one of four desktops built on FreeBSD 15.1, or try the native desktop of GhostBSD, NomadBSD, or helloSystem. Each edition comes on its own installed virtual hard disk (VDI). Attach it to a new VirtualBox machine to start the desktop.

**Companion project** · [OpenBSD 8 desktops for VirtualBox](https://github.com/AlfredoLlaquet/OpenBSD8-VM-for-VirtualBox)

Created and directed by **Alfredo Llaquet-Alsina**. Implemented by **ChatGPT**.

## Choose your desktop

All seven disks were tested in **VirtualBox 7.2.22**. The first four pair FreeBSD 15.1-RELEASE with one desktop. GhostBSD, NomadBSD, and helloSystem use their own releases. Sizes shown for split downloads include every archive part.

| Edition | What you get | Recommended RAM | Download |
| --- | --- | ---: | --- |
| Xfce | A familiar panel, applications menu, and Thunar file manager. | 3 GiB | [2 parts · 2.87 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-xfce-46054179766-1) |
| GNOME | An Activities overview, searchable apps, and the Files browser. | 6 GiB | [2 parts · 3.15 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-gnome-46054190246-1) |
| KDE Plasma | A customizable panel, Dolphin file manager, and Konsole terminal. | 6 GiB | [3 parts · 5.39 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-plasma-46053271573-1) |
| cwm | A charcoal desktop with keyboard shortcuts, a slim panel, and a live system monitor. | 3 GiB | [2 parts · 2.99 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-cwm-46050044052-1) |

### FreeBSD-based distributions

All three editions have public 7-Zip archives. The helloSystem VDI can also be downloaded directly from its public release. The single-file GhostBSD and NomadBSD downloads require GitHub sign-in and expire on December 30, 2026.

| Edition | What you get | Guest RAM | Download |
| --- | --- | ---: | --- |
| GhostBSD 26.3.R15.1p6 | The official MATE desktop with Caja and GhostBSD’s graphical update tools. | 8 GiB | [2 parts · 2.74 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/development-ghostbsd-46395902428-1) · [single VDI · 3.63 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46395902428/artifacts/15369355417) |
| NomadBSD 141R-20240711 | A persistent Xfce desktop with a writable data partition, based on FreeBSD 14.1. | 4 GiB | [2 parts · 3.09 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/development-nomadbsd-46393633023-1) · [single VDI · 5.25 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46395026108/artifacts/15367271112) |
| helloSystem 0.8.1 | A desktop with a global menu bar, Filer, and application bundles, based on FreeBSD 13.1. | 4 GiB | [single VDI · 1.82 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/development-hellosystem-46482003026-1/helloSystem-0.8.1-0H324-amd64.vdi) · [1 part · 1.11 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/development-hellosystem-46482003026-1) |

## Set up VirtualBox

You need VirtualBox on a 64-bit Intel or AMD computer. These are x86-64 guests. VirtualBox on an Apple silicon Mac or an ARM-based Windows computer requires a different guest architecture. **Host** means your normal computer. **Guest** means the system running inside the VM window.

1. **Download one edition.** If you downloaded a single **`.vdi`**, keep it in a permanent folder and go straight to step 2. For an archive, open the edition’s release page and expand **Assets**. Download every file ending in `.7z.001`, `.002`, and so on into one folder. For helloSystem, `.7z.001` is the complete archive. Open the first part with 7-Zip or an archive manager that supports split 7z files, and extract once. GitHub’s **Source code** links contain the build scripts. The original four editions also include a `START-HERE.txt` guide. The GhostBSD, NomadBSD, and helloSystem archives each contain one VDI. Move the extracted `.vdi` to a permanent folder before you attach it.
2. **Create the machine.** In VirtualBox Manager, click **New**, give the VM a name such as **FreeBSD Plasma**, and select **BSD → FreeBSD (64-bit)**. Leave **ISO Image** empty. Use the memory shown above. Set **1 processor** for KDE Plasma or NomadBSD. Give the other editions **2 processors**. In VirtualBox, 3, 4, 6, and 8 GiB are **3072, 4096, 6144, and 8192 MB**, respectively. Leave **UEFI** unchecked.

   If the wizard offers **Use an existing virtual hard disk file**, select that option, then browse to the `.vdi` file you downloaded or extracted in step 1 and choose it. This attaches the file as the new VM’s hard drive. It already contains the operating system and your chosen desktop. If the wizard skips this option, finish creating the VM and attach the disk in step 3.

3. **Attach the disk.** With the machine powered off, open **Settings → Storage**. Switch to **Expert** view if necessary. Find **Controller: AHCI** or add an **AHCI (SATA)** controller. If the wizard placed the extracted VDI under **Controller: IDE**, drag its entry onto **Controller: AHCI**. To attach it manually, select the AHCI controller, click **Add Hard Disk**, then **Add** to locate the VDI and **Choose**. Remove the attachment of any blank disk the wizard created. The downloaded VDI should be the only hard disk, on **AHCI port 0**. The empty IDE optical drive can stay where it is.
4. **Set the remaining hardware.** In the VM’s **Settings** window, apply the settings in the table below.

| VirtualBox setting | What to select |
| --- | --- |
| System → Motherboard | Under **Features**, check **I/O APIC** and leave **UEFI** unchecked to use legacy BIOS. |
| System → Motherboard → Pointing Device | Choose **USB Tablet**. Enable the USB controller if prompted. USB 1.1 (OHCI) is sufficient. |
| Display → Screen | Choose **VMSVGA**, set video memory to **128 MB**, and leave **3D Acceleration** unchecked. |
| Network → Adapter 1 | Choose **NAT** and the **Intel PRO/1000 MT Desktop (82540EM)** adapter. Check **Cable Connected**. |

5. **Save the settings.** Click **OK**. Your VM is now ready to start.
6. **Start the VM.** In VirtualBox Manager, select the FreeBSD VM you just created and click **Start**.
7. **Open your desktop.** GhostBSD opens MATE as `desktop`. NomadBSD opens Xfce as `nomad`. helloSystem opens Filer and the menu bar as `desktop`. For the four original FreeBSD desktops, sign in as `desktop` using the password below and press **Enter**. Password fields can stay blank while you type. The initial keyboard layout is US English. [Sign in and change the passwords](#sign-in-and-change-the-passwords)

## Recommended desktop settings

**GNOME only.** When the FreeBSD VM locks after sitting idle, it can accept the correct password and take you straight back to the lock screen. We recommend turning off automatic screen blanking after your first sign-in so the display stays on while the VM is idle.

Open **Settings → Power** and set **Screen Blank** to **Never**.

## Sign in and change the passwords

| Account | Public initial password | Purpose |
| --- | --- | --- |
| `desktop` | `OpenSesame` | Everyday account for the four FreeBSD desktops, GhostBSD, and helloSystem |
| `nomad` | `OpenSesame` | Everyday account for NomadBSD |
| `root` | `CheckOut_TheCrumbs.org` | System administration through `su -` |

In a terminal, run `passwd` to change the desktop password. Then run `su -`, enter the initial root password, and run `passwd` again to set your own root password. Type `exit` to return to the desktop account. Do this before enabling incoming network access.

## Using your edition

### Xfce

Open the applications menu on the panel. Thunar manages files. **Alt+F2** opens the launcher, where you can type `xterm`. Use the logout menu to shut down.

Xfce Session `4.20.4`. The extracted VDI initially occupies **10.1 GB** on the host and can grow to **48 GiB**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-xfce-46054179766-1)

![FreeBSD with Xfce running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-xfce-46054179766-1/desktop.png)

### GNOME

Press **Super** (the Windows or Command key sent to the guest) for the Activities overview. Start typing an application name to find it. **Files** opens your home folder. The system menu at the top right contains the power controls.

GNOME Shell `47.10`. The extracted VDI initially occupies **10.9 GB** on the host and can grow to **48 GiB**. It also reached the desktop at **4 GiB**. The full interactive test used **6 GiB**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-gnome-46054190246-1)

![FreeBSD with GNOME running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-gnome-46054190246-1/desktop.png)

### KDE Plasma

Use the application launcher on the panel or press **Alt+Space** to search. **Dolphin** manages files, **Konsole** opens a terminal, and **System Settings** controls the desktop’s appearance.

Plasma Workspace `6.7.5_1`. The extracted VDI initially occupies **15.0 GB** on the host and can grow to **48 GiB**. It also reached the desktop at **4 GiB**. The full interactive test used **6 GiB**. Both successful VirtualBox tests used **1 processor**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-plasma-46053271573-1)

![FreeBSD with KDE Plasma running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-plasma-46053271573-1/desktop.png)

### cwm

Press **Super+P**, type a program name, and press **Enter**. The bottom panel shows open windows, the notification area, and the clock. Conky displays CPU, memory, and disk usage. The active window has a thin muted-gold border. **Super+F1** opens the shortcut guide inside the VM. To unlock, press **Space**, type the desktop password, and press **Enter**.

| Shortcut | Action |
| --- | --- |
| Super+Enter / Super+T | Open xterm / open or reattach tmux |
| Super+E / Super+M | Open PCManFM-Qt / Midnight Commander |
| Super+B / Super+L | Open Firefox / lock the screen |
| Print Screen | Save a PNG to `~/Pictures/Screenshots` |
| Alt+Tab / Alt+Shift+Tab | Cycle windows forward / backward |
| Super+F / Super+W | Toggle full screen / close the active window |
| Super+1 through Super+4 | Show a workspace |
| Super+Shift+1 through Super+Shift+4 | Move the active window to a workspace |
| Super+Shift+Q | Log out to the greeter |

cwm `7.9`. The extracted VDI initially occupies **10.0 GB** on the host and can grow to **48 GiB**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-cwm-46050044052-1)

![FreeBSD with cwm running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-cwm-46050044052-1/desktop.png)

### GhostBSD

MATE’s **Applications** menu groups programs by purpose. **Places → Home Folder** opens Caja. **Ctrl+Alt+T** opens a terminal. Software Station browses applications and Update Station checks for system updates. [GhostBSD](https://www.ghostbsd.org/)

GhostBSD `26.3.R15.1p6` runs FreeBSD `15.1-RELEASE-p6`. The extracted VDI initially occupies **3.63 GB** on the host and can grow to **48 GiB**. MATE and its terminal were tested with **8 GiB** and **2 processors**. [Release files](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/development-ghostbsd-46395902428-1) · [VirtualBox verification](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46395902428/job/141769714240)

![GhostBSD with MATE running in VirtualBox](docs/screenshots/ghostbsd.png)

### NomadBSD

Xfce opens with the `nomad` account. **Super+E** opens the file manager and **Ctrl+Alt+T** opens the terminal. Save your files under your home folder. NomadBSD keeps them on the VDI across shutdowns. The first-run disk setup has already been completed. [NomadBSD handbook](https://nomadbsd.org/handbook/handbook.html)

NomadBSD `141R-20240711` runs FreeBSD `14.1-RELEASE-p2`. The extracted VDI initially occupies **5.25 GB** on the host and can grow to **48 GiB**. The Xfce terminal and the guest-requested reboot were tested with **4 GiB** and **1 processor**. [Release files](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/development-nomadbsd-46393633023-1) · [VirtualBox verification](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46393633023)

![NomadBSD with Xfce running in VirtualBox](docs/screenshots/nomadbsd.png)

### helloSystem

The menu bar at the top follows the active application. Open your home folder in **Filer**. On a PC keyboard, helloSystem uses **left Alt** for Command. In Filer, press **left Alt+T** to open QTerminal. You can also double-click **QTerminal** in the `/Applications/Utilities` folder. [helloSystem user guide](https://hellosystem.github.io/docs/user/getting-started.html)

Build `0H324` of helloSystem `0.8.1` uses FreeBSD `13.1-RELEASE`. Upstream support for FreeBSD 13.1 ended July 31, 2023. The VDI initially occupies **1.82 GB** on the host and can grow to **48 GiB**. The desktop and reboot were tested with **4 GiB** and **2 processors**. [Release files](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/development-hellosystem-46482003026-1) · [VirtualBox verification](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46482003026/job/142075460857) · [FreeBSD release support](https://www.freebsd.org/security/unsupported/)

![helloSystem with Filer and the global menu bar running in VirtualBox](docs/screenshots/hellosystem.png)

### Shut down or troubleshoot

Use the desktop’s power menu when available. From any edition, run `su -` in a terminal, enter the root password, then run `shutdown -p now`. Wait until VirtualBox reports **Powered Off** before copying a disk. Your next start retains your files and settings.

| Symptom | What to check |
| --- | --- |
| No bootable medium, or an installer starts | Attach the extracted VDI to AHCI port 0, keep the optical drive empty, and leave **UEFI** unchecked. |
| The VM is taking a long time to boot | The VM may be paused. In the VM window, open the **Machine** menu. If **Pause** is checked, select it to clear the check mark and resume booting. The VM may pause more than once during startup, so repeat this step if it happens again. |
| If the screen stays black or the desktop fails to appear after login | Check the graphics controller, video memory, 3D setting, and the edition’s RAM. Try changing the graphics controller to **VBoxVGA**. |
| GhostBSD pauses at **Starting xconfig** on its first boot | Let its hardware check finish. The MATE panel appears after the text screen changes to graphics. |
| The mouse is captured | Select USB Tablet. The Host key shown at the bottom of the VM window releases captured input. |
| Login fails | Check capitalization and the US keyboard layout. The root password contains both an underscore and a period. |
| No network | Recheck NAT, the Intel adapter model, and Cable Connected. |
| VirtualBox reports a duplicate disk UUID | Use VirtualBox’s **Clone** command when making an independent copy of an already registered VM. |

## Nerd Section

### How the image is prepared and verified

For the original Xfce, GNOME, KDE Plasma, and cwm editions, the first time the build starts FreeBSD, there is already an operating system on the disk. There is no graphical login, and the disk has yet to grow to its advertised size. By the time the same installation reaches VirtualBox, it can accept a password at a greeter, open a window, and bring up a network connection. The work in between explains a few otherwise curious choices, including why the Plasma edition uses an older package branch and recommends a single virtual CPU.

#### Turning a cloud disk into a desktop disk

The starting point is FreeBSD’s official `FreeBSD-15.1-RELEASE-amd64-BASIC-CLOUDINIT-ufs.qcow2.xz`. Its name tells you the architecture, the first-boot configuration it accepts, the Unix File System (UFS) inside it, QEMU’s copy-on-write disk format (QCOW2), and the compression used for delivery (XZ). The builder downloads it over HTTPS and checks the **compressed file** against the SHA-256 recorded in the build script before decompressing it. That pins the build to a particular upstream file. The expected value can also be looked up in the FreeBSD release directory. [Preparation script and pinned digest](editions/checkpoint.py) · [FreeBSD image and checksum manifest](https://download.freebsd.org/releases/VM-IMAGES/15.1-RELEASE/amd64/Latest/)

QEMU’s disk utility then increases the disk’s virtual capacity to 48 GiB. This changes how many sectors the virtual controller can address. The filesystem has a separate idea of its own boundaries. During the first boot, FreeBSD’s `growfs` service makes the extra space usable inside the guest. Increasing the capacity from outside and growing the filesystem from inside are two distinct operations. You can see their results at either end of the process in the release’s `IMAGE-INFO.txt` and `verification.txt`.

To pass instructions into the guest, the build attaches a tiny, temporary virtual CD labeled `cidata`. On it, `meta-data` supplies an instance identifier and hostname, and `user-data` contains the shell script for the chosen edition. FreeBSD’s first-boot utility, `nuageinit`, reads this **NoCloud** seed during startup. QEMU runs on the Ubuntu build host. The package commands on the seed execute inside FreeBSD, where the guest’s own tools choose and install their dependencies. All the “cloud” involved fits on a virtual CD attached to one machine. [FreeBSD’s account of nuageinit](https://www.freebsd.org/status/report-2025-07-2025-09/nuageinit/) · [Guest package script](guest/packages.sh)

The timing of that first shutdown matters. Here the package stage powers the guest off from inside its own first-boot script. If the normal end-of-boot cleanup has yet to run, a leftover `/firstboot` marker and cached instructions can tell the next boot to do the job again. The builder disables the one-time services and clears the marker and cached commands. The export step also supplies a harmless final seed to handle checkpoints made before that cleanup was added. The release goes out as an ordinary bootable disk. Its next owner can start it with an empty optical drive. [First-boot cleanup and export](editions/export.py)

#### From the package checkpoint to a portable VDI

The powered-off, package-filled disk becomes an edition-specific **checkpoint**. To configure a desktop, the exporter opens a new QCOW2 overlay backed by that checkpoint. The overlay records the blocks written during configuration and gets the rest from its backing disk. It can therefore change the greeter, enable services, and install user settings without repeating the package installation. For this stage a temporary HTTP server on the build host supplies the configuration files to the guest. The settings themselves are installed on the disk.

Provisioning selects the video console for the next boot and sets up the graphical session. It removes the build machine’s SSH host keys, DHCP leases, and generated machine identifiers. A published image is meant to be copied. Each installed copy should generate its own SSH server identity even though it started from the same download. The exporter requests a clean shutdown over the existing connection and waits for QEMU to exit before reading the disk for conversion. [Guest provisioning](guest/provision.sh)

`qemu-img convert` reads the configured overlay together with its backing disk and produces one standalone Virtual Disk Image (VDI) for VirtualBox. Then `qemu-img compare` checks whether both representations return the same data at the same virtual disk addresses. This matters because the first sectors contain the partition table and boot code just as surely as later sectors contain the desktop. The files have different headers and allocation tables by design. Once the comparison passes, a SHA-256 hash records the exact bytes of the VDI that the project intends to publish. [QEMU disk image tools](https://www.qemu.org/docs/master/tools/qemu-img.html) · [Checking the downloaded VDI](#reading-the-release-evidence-and-checking-a-download)

#### A login test with a keyboard, a screen, and a witness

The exported disk now meets **VirtualBox 7.2.22**. The verifier gives it an independent, byte-for-byte copy of the VDI. Registering a disk can change its header, and a normal boot writes logs and generates fresh keys. Keeping a separate release copy lets the project check the original hash again after all that activity. VirtualBox provides a virtual keyboard and monitor. A temporary SSH connection through a host-loopback port gives the verifier a way to inspect the same guest from another direction. [VirtualBox machine definition](editions/vbox.py) · [Desktop verifier](editions/check.py)

On GNOME the greeter has a running `gnome-shell` of its own. Counting that process as a successful login would be like counting the usher as the audience. The verifier waits for the greeter to paint the screen, types the account name, recognizes the password prompt, and enters the password through the virtual keyboard. After login it requires a shell process **owned by the desktop user**. On Plasma it looks for both `kwin_x11` and `plasmashell`, then inspects X11 windows for the panel. The Xfce check looks for the session manager, window manager, panel, and desktop process.

The verifier then opens an xterm in the live graphical session. On GNOME and Plasma, a temporary autostart entry in the test copy gives it access to the same display and session environment as a program launched at login. It types `tty` and `id -un` into the terminal and reads the saved output through SSH. Plasma’s published test returned `/dev/pts/2` and `desktop`. That pseudo-terminal is the connection between xterm and the shell that received the keystrokes. Its number can change. A screenshot alone could never tell you which account received the input.

The full test also authenticates through `su`, checks the address on `em0` and its default route, and fetches FreeBSD’s checksum list over HTTPS. Finally it requests a reboot, waits for a different `kern.boottime`, and checks for the greeter a second time. The cwm edition gets two extra exercises. Its keyboard shortcuts must open and close the file manager, and the desktop password must successfully unlock the screen. The release screenshots and `verification.txt` record different parts of this journey. [Example Plasma test report](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-plasma-46053271573-1/verification.txt)

### How the three distributions supply their desktops

GhostBSD supplies its own package repositories and update tools along with the MATE desktop. NomadBSD organizes its desktop and its space for personal files around a portable disk. helloSystem packages Filer, its menu bar, and its window manager with its own installer. To preserve those choices, each build starts with the named project’s amd64 release. The downloader checks the complete upstream file against a pinned SHA-256 before the first guest command runs. [Media and digests](editions/distributions/media.py)

#### GhostBSD and the ZFS snapshot

The GhostBSD ISO carries its installed files in `/data/system.img`. This is a **ZFS send stream**. It describes a filesystem snapshot. The builder boots a disposable FreeBSD helper, attaches the ISO read-only, and creates a GPT on a separate blank 48 GiB disk. It receives the stream into `ghostroot/ROOT/default` and sets the pool’s `bootfs` to that dataset. GhostBSD’s own `pmbr` and `gptzfsboot` go onto the target so VirtualBox’s legacy BIOS can start it with the optical drive empty. [Guest installation script](editions/distributions/ghostbsd.sh) · [GhostBSD live-media builder](https://github.com/ghostbsd/ghostbsd-build)

The snapshot contains a live-media account and installer settings. The builder removes those, creates the everyday account from the guest’s skeleton, and configures LightDM to open MATE. On the installed disk, `zpool get bootfs ghostroot` identifies the boot environment, `df -h /` shows the mounted root, and `cat /etc/version` reports the GhostBSD release. GhostBSD’s first boot runs its native `xconfig` hardware detector before LightDM. During verification, the guest showed `ghostroot/ROOT/default` mounted on `/`, with 46G in total, 2.7G used, and 43G available. Both the original boot and the reboot opened a MATE terminal as `desktop`. [Two-boot test](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46395902428/job/141769714240)

#### NomadBSD and the space after the last partition

NomadBSD supplies a raw disk image compressed with LZMA. The build checks both published digests, one for the download and one for the decompressed image. It copies those sectors into a writable build disk, compares them, then increases the disk’s virtual capacity to 48 GiB. Changing that capacity **before setup** matters. NomadBSD’s first-run program creates its writable data partition from the space it finds after the original partitions. [NomadBSD’s VirtualBox instructions](https://nomadbsd.org/handbook/handbook.html) · [Image conversion](editions/distributions/build.py)

The helper places a one-time script on the writable `nomadroot` filesystem. NomadBSD itself boots and runs the backend used by its setup wizard. The installer mounted `/dev/label/nomaddata` on `/data`. The backend fills the home directory with Xfce’s defaults and configures the keyboard and login. The script removes itself before powering off. In the running guest, `df -h / /data` shows why free space on the 3.9 GiB system partition can look scarce while the larger data partition still has room for your files. [NomadBSD build settings](editions/distributions/nomadbsd.sh) · [Upstream setup backend at this release](https://github.com/nomadbsd/NomadBSD/tree/20240711/src/nomadbsd-setup-gui/backend)

#### helloSystem and the live installer

The stable 0.8.1 ISO contains both a bootable live system and the files for an installed one. The project publishes an MD5 for build `0H324`. After matching it to the download, we recorded its SHA-256 so the builder can check the same file on every run. The builder enables helloSystem’s own startup hook in a temporary copy of the ISO. A small virtual USB stick supplies settings for `furybsd-install`, the program behind **Install helloSystem**. This runs inside the release’s own FreeBSD 13.1 guest. [Upstream release](https://github.com/helloSystem/ISO/releases/tag/r0.8.1) · [Upstream installer](https://github.com/helloSystem/ISO/blob/r0.8.1/overlays/uzip/furybsd-live-settings/files/usr/local/bin/furybsd-install) · [Build settings](editions/distributions/hellosystem.sh)

The installer creates a GUID partition table, installs the BIOS and EFI boot files, and copies the files from the read-only live filesystem into a ZFS boot environment on the blank 48 GiB disk. It creates the `desktop` account from helloSystem’s own defaults. The build enables SLiM for automatic login, selects US English and UTC, and leaves incoming SSH disabled. VirtualBox then starts a copy of the exported VDI with legacy BIOS and the optical drive empty. On both boots, `df -h /` in the graphical terminal reported `zroot/ROOT/default` mounted on `/`, with 1.6G used and 44G available. Both times, `desktop` owned `Filer`, `Menu`, and `kwin_x11`, and the guest had a route through the NAT gateway. [Disk installation](editions/distributions/build.py) · [Two-boot test](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/actions/runs/46482003026/job/142075460857)

A visible wallpaper was an incomplete test of this desktop. Filer could draw it even when the release’s LLVM graphics code stopped KWin before the menu bar appeared. The VDI turns off KWin’s X11 compositing for this account. KWin still manages the windows. In Filer, **left Alt+T** invokes **Tool → Open Terminal**, which opens the bundled QTerminal. The VirtualBox test types into that window on both boots. [Filer’s command](https://github.com/helloSystem/Filer/blob/d770f467b441956d2a79f0a1e8debc52f71b9a91/src/main-win.ui#L700-L706) · [Guest checks](editions/distributions/verify.py)

### How a 5.39 GB download becomes a 48 GiB disk

The Plasma edition gives a worked example. The three archive volumes total **5.39 GB** to download. The extracted VDI is **14,966,522,368 bytes** on the host. VirtualBox presents a **48 GiB** disk, and `df -h /` in the guest reports a **45G** UFS root filesystem. Compression accounts for the download size. The VDI allocates space on the host as the guest writes to new blocks. The controller advertises the full capacity in GiB (1,073,741,824 bytes each), and the guest reports what one filesystem can use after partitioning and filesystem bookkeeping. [Plasma disk inventory](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-plasma-46053271573-1/IMAGE-INFO.txt)

```sh
gpart show -l
df -h /
mount
```

Inside FreeBSD, `gpart show -l` shows the boundaries and labels recorded in the GUID partition table (GPT). `df` reports the size, use, and available space on the mounted root filesystem. `mount` connects these views by showing that the root device is `/dev/gpt/rootfs`. You will also see an EFI system partition mounted at `/boot/efi`. That partition came with the upstream disk. The VM settings select which firmware actually starts this machine, and the four original FreeBSD editions completed their tests with legacy BIOS. [FreeBSD Handbook on storage](https://docs.freebsd.org/en/books/handbook/disks/)

### Why GNOME and Plasma take different routes to the screen

FreeBSD’s base release and its desktop packages have separate version histories. `freebsd-version -kru` reports the installed kernel, running kernel, and installed userland. This is handy just after a kernel update, when a reboot can still be pending. `pkg -vv` shows the configured package repositories. `pkg query '%n-%v'` lists installed package names and versions in the form used for `PACKAGES.txt`. Here `FreeBSD-ports` uses the official signing-key fingerprints in `/usr/share/keys/pkg`. Xfce, GNOME, and cwm use the **latest** branch. Plasma uses **quarterly**, whose versions move on a different schedule. Root can use `pkg update` and `pkg upgrade` to refresh and apply package updates for the configured repositories. [FreeBSD Handbook on packages and branches](https://docs.freebsd.org/en/books/handbook/ports/)

The choice for Plasma came down to the display. Xorg is configured to use the VESA driver on VirtualBox’s BIOS framebuffer, with 1024×768 preferred and 800×600 as a fallback. This provided a visible display across the handoff from greeter to desktop. In the catalogs used for this release, the newer Plasma 6.8.3 used Wayland. Trying to run its compositor inside Xorg still called for DRI3 1.2, a direct-rendering interface that this virtual display did not supply. The quarterly repository provided a matched Plasma 6.7.5 and KWin X11. The resulting `plasma6-plasma-workspace-6.7.5_1` ran the complete desktop on this hardware profile. That final `_1` is the FreeBSD port revision. [KWin’s graphics capability check](https://github.com/KDE/kwin/blob/v6.8.3/src/backends/x11/x11_windowed_backend.cpp#L217) · [Package selection](guest/packages.sh) · [Plasma session script](guest/plasma-session.sh)

| Edition | The path from authentication to applications |
| --- | --- |
| Xfce | X.Org’s xdm reads `~/.xsession`. `dbus-run-session` supplies a message bus for programs in that login, then `startxfce4` brings up Xfce. The release records `xfce4-session-4.20.4`. |
| GNOME | GDM presents the greeter and starts a GNOME Xorg session after authentication. FreeBSD starts the system D-Bus service and mounts procfs at `/proc`. The packaged `gnome-shell-47.10` runs the user’s desktop. |
| KDE Plasma | xdm starts `~/.xsession`. It makes a private runtime directory when needed, requests software rendering, and runs `startplasma-x11` with ConsoleKit and a session bus. KWin manages windows with compositing disabled. |
| cwm | xdm starts a short shell script and the FreeBSD port of OpenBSD’s cwm. The screen-locking command `xlock` comes from the `xlockmore` package. |

The one-CPU recommendation for Plasma also comes from a particular observation. With two virtual CPUs, VirtualBox on a nested Intel build host stopped in its own device-lock code with `VERR_VMM_RING0_ASSERTION`. The verifier saves that host log and retries that specific failure on a fresh disk copy with one virtual CPU. The full 6 GiB Plasma test and a separate 4 GiB login test both passed with one. GNOME also reached its desktop at 4 GiB, with two CPUs. The full interactive trials for those two editions used 6 GiB. Xfce and cwm completed theirs at 3 GiB with two CPUs. The shorter 4 GiB trials end after login and desktop startup. [Retry condition and CPU accounting](editions/verify-desktop.sh)

### Following a keystroke through the cwm edition

Pressing **Super+M** illustrates how little machinery this desktop needs. In `~/.cwmrc` the `4-m` binding runs `xterm -e mc`. cwm recognizes the key combination, xterm creates a graphical terminal, and Midnight Commander runs inside it. **Super+E** starts PCManFM-Qt directly as a graphical application. **Super+T** starts or reattaches a named tmux session inside xterm, so the shell in tmux can outlive its terminal window. [cwm bindings](guest/cwm/home/.cwmrc) · [Installed keyboard guide](guest/cwm/KEYS.txt)

The login script creates a session D-Bus if necessary, merges X resources, and asks GTK applications to use dark colors. feh sets the wallpaper. tint2 draws the panel and task list, and Conky paints system statistics in its own X11 window. Picom uses XRender to combine window contents on this display. dunst handles notifications and Parcellite remembers the guest’s X11 clipboard entries. The last line, `exec cwm`, replaces the shell with the window manager. Exiting cwm ends that login and lets xdm present another greeter. [Complete session script](guest/cwm/bin/mvm-cwm-session)

To change the look of one component, follow the program that draws it. xterm gets its green foreground and JetBrains Mono font from `~/.Xresources`. The one-pixel focused border belongs to cwm. GTK settings and the Qt 6 style selected through `qt6ct` give applications a common appearance. `~/.config/tint2/tint2rc` controls the panel, and `~/.config/conky/conky.conf` controls the monitor. In the cwm test, `fc-match` confirms the actual font and the verifier locates the Poppler plugin Zathura uses to open PDFs. [Shipped configuration files](guest/cwm/home/.config) · [X resources](guest/cwm/home/.Xresources)

Print Screen calls a script that gives `scrot` a timestamped PNG filename. LXAppearance edits GTK appearance settings. Vim and Geany offer terminal and graphical editors, Firefox handles the web, and mpv plays media. Fastfetch prints a one-time system summary while Conky samples the running system. [Screenshot script](guest/cwm/bin/mvm-screenshot) · [Application selection](guest/packages.sh)

### What the guest can see of its host

In the original four editions, FreeBSD sees the emulated Intel network adapter as `em0`. Its `SYNCDHCP` setting requests a lease during interface startup. The Plasma report shows `10.0.2.15` for the guest and `10.0.2.2` for the default gateway. VirtualBox translates outgoing connections through the host. The standard setup has no incoming port forward. To inspect a live copy, `ifconfig em0` answers whether it has an address, while `route -n get default` identifies where it will send traffic destined for other networks. SSH accepts the regular account, and a member of `wheel` can use `su -` for administration. Direct root SSH login is disabled.

The USB tablet reports an absolute pointer position, which is why the mouse can track the host pointer even with the guest integration services disabled. The `virtualbox-ose-additions-72` package is installed. This profile leaves `vboxguest` and `vboxservice` disabled, and an XDG autostart override suppresses the login client on the full desktops. The cwm session starts its own list of clients. With these settings, the display modes come from the guest’s Xorg configuration, and files can travel over the network. [Guest hardware configuration](guest/provision.sh) · [VirtualBox 7.2 User Guide](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/)

### Reading the release evidence and checking a download

For the four original FreeBSD editions, the release includes the following files.

| Release file | What you can learn from it |
| --- | --- |
| `IMAGE-INFO.txt` | The source commit, package-preparation and verification runs, tested RAM and CPU count, virtual capacity, VDI byte length, and VDI hash. |
| `PACKAGES.txt` | The exact package versions and FreeBSD port revisions present on the tested disk. |
| `verification.txt` and `4096-MiB.txt` | The full run records the session, terminal, network, and second boot. GNOME and Plasma have a separate report for the lower-memory login trial. |
| `before-login.png`, `desktop.png`, `terminal.png` | The greeter, the user’s workspace, and the terminal as seen from the virtual monitor. |

Each numbered 7-Zip volume has an entry in `SHA256SUMS-downloads.txt`. Download all parts of one edition into a single directory before checking them. Linux can verify the set with `sha256sum -c SHA256SUMS-downloads.txt`. To check a file individually, use `sha256 filename` on either BSD, `shasum -a 256 filename` on macOS, or `Get-FileHash filename -Algorithm SHA256` in PowerShell, and compare the 64 hexadecimal digits. After extraction, the archive’s `SHA256SUMS` identifies the VDI itself. Verify it **before its first boot**, when its bytes still match the published disk.

For the four original FreeBSD editions, the maintainer can trace the same steps in reverse from a release to its inputs. **Prepare desktop packages** keeps a powered-off checkpoint for two days. The release workflow accepts a preparation run ID or finds the newest available checkpoint for the selected edition on `main`. After the VirtualBox test it checks the original VDI hash again, creates volumes of at most 1,800 MiB, tests the archive, and hashes the VDI streamed out of it. Finally it compares every uploaded asset’s size and SHA-256 with the local file before making the release public. The report establishes what happened to one particular disk. Its checksum lets a reader establish that the very same disk arrived. [Preparation workflow](.github/workflows/prepare.yml) · [Packaging](editions/package.sh) · [Publication](editions/publish.sh)

For the distribution editions, the release notes list the SHA-256 of every part and of the extracted VDI. Each archive contains only its edition’s disk. The verification run extracts the archive, checks the VDI hash, and starts a separate copy in VirtualBox. In a graphical terminal, it records the signed-in account, the pseudo-terminal, the desktop process, the FreeBSD version, the default gateway, and the boot time. It repeats the check after reboot. A second boot time distinguishes an actual restart from a terminal that has simply stayed open. The prerelease is published after its uploaded parts match the recorded sizes and digests. Each verification also offers a single-file VDI for 30 days with GitHub sign-in. The public release archives remain available afterward. At 1,818,427,904 bytes, the helloSystem VDI also fits within GitHub’s 2 GiB limit per release asset, so its public release includes the disk itself. [VirtualBox checks](editions/distributions/verify.py) · [Publication](editions/distributions/publish.sh)

## License

The project’s original scripts, workflows, configuration, and documentation use the [Unlicense](LICENSE). The operating systems and bundled applications retain their individual licenses. [Third-party notices](THIRD-PARTY-NOTICES.txt).

### Alfredo Llaquet-Alsina is not only a BSD enthusiast, but also a writer. Please visit [www.TheCrumbs.org](https://www.thecrumbs.org/) and take a look at his work, free for everyone.
