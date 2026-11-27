# FreeBSD 15 desktops for VirtualBox

Choose Xfce, GNOME, KDE Plasma, or cwm. Each download contains a separate virtual hard disk with FreeBSD 15.1-RELEASE and one desktop already installed. Attach the disk in VirtualBox and sign in.

**Companion project** · [OpenBSD 8 desktops for VirtualBox](https://github.com/AlfredoLlaquet/OpenBSD8-VM-for-VirtualBox)

Created and directed by **Alfredo Llaquet-Alsina**. Implemented by **ChatGPT**.

## Choose your desktop

All four disks were tested in **VirtualBox 7.2.22**. The download size includes every archive part.

| Edition | What you get | Recommended RAM | Download |
| --- | --- | ---: | --- |
| Xfce | A familiar panel, applications menu, and Thunar file manager. | 3 GiB | [2 parts · 2.87 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-xfce-46054179766-1) |
| GNOME | An Activities overview, searchable apps, and the Files browser. | 6 GiB | [2 parts · 3.15 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-gnome-46054190246-1) |
| KDE Plasma | A customizable panel, Dolphin file manager, and Konsole terminal. | 6 GiB | [3 parts · 5.39 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-plasma-46053271573-1) |
| cwm | A charcoal desktop with keyboard shortcuts, a slim panel, and a live system monitor. | 3 GiB | [2 parts · 2.99 GB](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-cwm-46050044052-1) |

## Set up VirtualBox

You need VirtualBox on a 64-bit Intel or AMD computer. These are x86-64 guests. VirtualBox on an Apple silicon Mac or an ARM-based Windows computer requires a different guest architecture. **Host** means your normal computer. **Guest** means the FreeBSD desktop inside the VM window.

1. **Download one edition.** On its release page, expand **Assets**. Download every file ending in `.7z.001`, `.002`, and so on into one folder. Open the first part with 7-Zip or an archive manager that supports split 7z files, and extract once. GitHub’s **Source code** links contain the build scripts. The extracted **`.vdi`** is the installed disk. Keep it in a permanent folder.
2. **Create the machine.** In VirtualBox Manager, click **New**, give the VM a name such as **FreeBSD Plasma**, and select **BSD → FreeBSD (64-bit)**. Leave **ISO Image** empty. Use the memory shown above. Set **1 processor** for KDE Plasma and **2 processors** for the other editions. In VirtualBox, 3 GiB is **3072 MB** and 6 GiB is **6144 MB**. Leave **EFI/UEFI** unchecked. Choose **Use an existing virtual hard disk file** if offered. Otherwise, finish the wizard and attach the disk in the next step.
3. **Attach the disk.** With the machine powered off, open **Settings → Storage**. Switch to **Expert** view if necessary. Find **Controller: AHCI** or add an **AHCI (SATA)** controller. If the wizard placed the extracted VDI under **Controller: IDE**, drag its entry onto **Controller: AHCI**. To attach it manually, select the AHCI controller, click **Add Hard Disk**, then **Add** to locate the VDI and **Choose**. Remove the attachment of any blank disk the wizard created. The downloaded VDI should be the only hard disk, on **AHCI port 0**. The empty IDE optical drive can stay where it is.
4. **Set the remaining hardware.** Use the settings in the table below. Click **OK**, select the VM, and click **Start**.
5. **Sign in as `desktop`.** Enter the password from the next section and press **Enter**. Password fields can stay blank while you type. The initial keyboard layout is US English.

| VirtualBox setting | Value |
| --- | --- |
| System → Motherboard | Legacy BIOS, I/O APIC enabled |
| System → Pointing Device | USB Tablet. Enable the USB controller if prompted. USB 1.1 (OHCI) is sufficient. |
| Display → Screen | VBoxVGA, 128 MB video memory, 3D acceleration off |
| Network → Adapter 1 | NAT, Intel PRO/1000 MT Desktop (82540EM), Cable Connected |

## Sign in and change the passwords

| Account | Public initial password | Purpose |
| --- | --- | --- |
| `desktop` | `OpenSesame` | Graphical login and everyday work |
| `root` | `CheckOut_TheCrumbs.org` | System administration through `su -` |

In a terminal, run `passwd` to change the desktop password. Then run `su -`, enter the initial root password, and run `passwd` again to set your own root password. Type `exit` to return to the desktop account. Do this before enabling incoming network access.

## Using your edition

### Xfce

Open the applications menu on the panel. Thunar manages files. **Alt+F2** opens the launcher, where you can type `xterm`. Use the logout menu to shut down.

Xfce Session `4.20.4`. The extracted VDI initially occupies **10.1 GB** on the host and can grow to **48 GiB**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-xfce-46054179766-1)

<details>
<summary>View the Xfce desktop</summary>

![FreeBSD with Xfce running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-xfce-46054179766-1/desktop.png)

</details>

### GNOME

Press **Super** (the Windows or Command key sent to the guest) for the Activities overview. Start typing an application name to find it. **Files** opens your home folder. The system menu at the top right contains the power controls.

GNOME Shell `47.10`. The extracted VDI initially occupies **10.9 GB** on the host and can grow to **48 GiB**. It also reached the desktop at **4 GiB**. The full interactive test used **6 GiB**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-gnome-46054190246-1)

<details>
<summary>View the GNOME desktop</summary>

![FreeBSD with GNOME running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-gnome-46054190246-1/desktop.png)

</details>

### KDE Plasma

Use the application launcher on the panel or press **Alt+Space** to search. **Dolphin** manages files, **Konsole** opens a terminal, and **System Settings** controls the desktop’s appearance.

Plasma Workspace `6.7.5_1`. The extracted VDI initially occupies **15.0 GB** on the host and can grow to **48 GiB**. It also reached the desktop at **4 GiB**. The full interactive test used **6 GiB**. Both successful VirtualBox tests used **1 processor**. [Release files and verification report.](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/tag/freebsd-15.1-plasma-46053271573-1)

<details>
<summary>View the KDE Plasma desktop</summary>

![FreeBSD with KDE Plasma running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-plasma-46053271573-1/desktop.png)

</details>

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

<details>
<summary>View the cwm desktop</summary>

![FreeBSD with cwm running in VirtualBox](https://github.com/AlfredoLlaquet/FreeBSD15-VM-for-VirtualBox/releases/download/freebsd-15.1-cwm-46050044052-1/desktop.png)

</details>

### Shut down or troubleshoot

Use the desktop’s power menu when available. From any edition, run `su -` in a terminal, enter the root password, then run `shutdown -p now`. Wait until VirtualBox reports **Powered Off** before copying a disk. Your next start retains your files and settings.

| Symptom | What to check |
| --- | --- |
| No bootable medium, or an installer starts | Attach the extracted VDI to AHCI port 0, leave the optical drive empty, and turn EFI off. |
| The desktop does not appear | Check the graphics controller, video memory, 3D setting, and the edition’s RAM. |
| The mouse is captured | Select USB Tablet. The Host key shown at the bottom of the VM window releases captured input. |
| Login fails | Check capitalization and the US keyboard layout. The root password contains both an underscore and a period. |
| No network | Recheck NAT, the Intel adapter model, and Cable Connected. |
| VirtualBox reports a duplicate disk UUID | Use VirtualBox’s **Clone** command when making an independent copy of an already registered VM. |

## Nerd Section

### Base system and disk layout

The image starts from the official FreeBSD 15.1-RELEASE/amd64 **BASIC-CLOUDINIT UFS** disk. `editions/checkpoint.py` pins the published SHA-256 of the compressed upstream image. QEMU expands the disk to 48 GiB before its first boot. FreeBSD’s `growfs` service expands the UFS filesystem. An ephemeral NoCloud seed supplies the package-install stage through FreeBSD’s own `nuageinit`. The downloadable disk boots independently of that seed. Inspect the result with `freebsd-version -kru`, `gpart show`, `df -h`, and `pkg info`.

| Session | Login and startup |
| --- | --- |
| Xfce | xdm starts Xfce inside its own D-Bus session. |
| GNOME | GDM starts the packaged GNOME Xorg session with system D-Bus and procfs. |
| Plasma | xdm starts the packaged Plasma X11 session under ConsoleKit and D-Bus. KWin uses the BIOS framebuffer with compositing disabled. |
| cwm | The FreeBSD cwm port and the X.Org xdm greeter from packages. The package `xlockmore` supplies the `xlock` command. |

The upstream [FreeBSD VM image directory](https://download.freebsd.org/releases/VM-IMAGES/15.1-RELEASE/amd64/Latest/) includes the compressed UFS disk and its checksum manifest. Xfce, GNOME and cwm use the signed **latest** FreeBSD 15 amd64 ports repository. Plasma uses the signed **quarterly** repository throughout the guest. Its Plasma 6.7.5 and KWin X11 are the newest matching X11 packages in the two catalogs used for these builds. Plasma 6.8.3 requires Wayland, and its nested X11 backend requires DRI3 1.2, which the virtual BIOS display does not provide. Each release records its exact package versions.

### Network, maintenance, and integration

FreeBSD uses DHCP on the emulated `em0` adapter. The public desktop account belongs to `wheel`. Incoming root SSH login is disabled, and the standard NAT profile forwards no ports. Provisioning removes SSH host keys, DHCP leases, and generated machine identifiers before export.

The guest uses the Xorg VESA driver and VirtualBox’s BIOS framebuffer. The USB Tablet provides absolute pointing. FreeBSD’s `virtualbox-ose-additions-72` package is installed, with its optional guest driver and service disabled in this hardware profile. Xfce, GNOME, and Plasma disable its login client with a per-user XDG autostart override. The cwm session starts its own list of applications. The default configuration supports file transfers over the network. Use `pkg -vv` to inspect configured repositories, and use `pkg update` and `pkg upgrade` as root for package updates. Inspect `freebsd-version -kru` after base-system updates and reboot when the kernel changes.

### The cwm environment

| Function | Programs and configuration |
| --- | --- |
| Shell and navigation | cwm, dmenu, tint2, xterm, tmux, PCManFM-Qt, Midnight Commander |
| Background and X11 services | feh, picom with `backend = "xrender"`, X11 Conky, dunst, xlock, scrot, Parcellite |
| Reading, editing, and media | Vim, Geany, Firefox, Zathura with the Poppler PDF plugin, mpv, Fastfetch |
| Appearance | JetBrains Mono, LXAppearance, dark Adwaita GTK and Qt styles, charcoal surfaces, muted-gold focus, green terminal text |

The session script loads X resources, starts the daemons, paints the wallpaper, and hands control to cwm. Adjust shortcuts in `~/.cwmrc`, the panel in `~/.config/tint2/tint2rc`, Conky in `~/.config/conky/conky.conf`, and the compositor in `~/.config/picom/picom.conf`. Parcellite manages the guest’s X11 clipboard. The keyboard guide is installed under `/usr/local/share/mvm/`.

### Build, verification, and checksums

The package stage boots the official system with QEMU, installs packages, and saves a powered-off QCOW2 checkpoint per edition. The release stage configures that edition, exports a standalone, dynamically allocated VDI, and compares its guest-visible sectors with the source. VirtualBox boots a disposable byte-for-byte copy of the exported VDI. The build checks the original file’s SHA-256 again after the graphical tests and after extraction from the archive. The following files accompany the numbered archives.

| Release file | What to inspect |
| --- | --- |
| `IMAGE-INFO.txt` | Source commit, package preparation run, verification run, virtual capacity, extracted file size, and the VDI’s SHA-256. |
| `PACKAGES.txt` | Installed packages, including their exact versions and port revisions. |
| `verification.txt` | Guest identity, graphical login, interactive xterm and its pseudo-terminal, DHCP address, default route, and two distinct boot times. The cwm report also records the file-manager and lock/unlock tests. |
| `4096-MiB.txt` | The separate 4 GiB login test for GNOME or Plasma. The full interactive test uses the recommended memory. |
| `before-login.png`, `desktop.png`, `terminal.png` | The greeter, the logged-in desktop, and the interactive terminal captured from the virtual monitor. |

On nested Intel runners, VirtualBox 7.2.22 occasionally stopped inside its own device lock with `VERR_VMM_RING0_ASSERTION`. For that specific error, the verifier retains the host log and tests a fresh disk copy with one processor. The release’s `IMAGE-INFO.txt` records the CPU count used for its full test.

For a numbered archive, download its checksum file and all volumes to one directory. On Linux use `sha256sum -c SHA256SUMS-downloads.txt`. On FreeBSD and OpenBSD use `sha256 filename`, on macOS use `shasum -a 256 filename`, and in Windows PowerShell use `Get-FileHash .\filename -Algorithm SHA256`. Compare the 64 hexadecimal digits. The extracted `SHA256SUMS` contains the hash of the VDI. Check it **before the first boot**, which writes to the disk.

To rebuild, use **Actions → Prepare desktop packages**, choose an edition, then use the edition release workflow with that preparation run’s ID. The temporary package checkpoint expires after two days. Leaving the run ID blank selects the newest available checkpoint for that edition on `main`. Package updates can change a later build. The published VM downloads live under **Releases**. Editing the README does not start a build.

Further reading: [FreeBSD documentation](https://docs.freebsd.org/en/books/handbook/), [VirtualBox 7.2 User Guide](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/).

## License

The project’s original scripts, workflows, configuration, and documentation use the [Unlicense](LICENSE). The operating system and bundled applications retain their individual licenses. [Third-party notices](THIRD-PARTY-NOTICES.txt).

### Alfredo Llaquet-Alsina is not only a BSD enthusiast, but also a writer. Please visit [www.TheCrumbs.org](https://www.thecrumbs.org/) and take a look at his work, free for everyone.
