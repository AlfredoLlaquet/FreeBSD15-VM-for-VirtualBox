#!/bin/sh
set -eu
export PATH=/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin
cd /tmp/mvm-edition
edition=$1
sysrc dbus_enable=YES sshd_enable=YES nuageinit_enable=NO firstboot_pkg_upgrade_enable=NO
sysrc vboxguest_enable=NO vboxservice_enable=NO
# Keep the optional additions installed without launching their client for a
# hardware profile that deliberately has no guest kernel service.
install -d /home/desktop/.config/autostart
cat > /home/desktop/.config/autostart/vboxclient.desktop <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=VirtualBox Guest Additions Client
Hidden=true
DESKTOP
# xdm's sample background script opens a root console on every login.
# Preserve the vendor backdrop and give the new desktop the whole screen.
setup=/usr/local/etc/X11/xdm/Xsetup_0
if [ -f "$setup" ]; then sed -i '' '/^[^#].*\/xconsole[[:space:]]/s/^/# /' "$setup"; fi
sysrc hostname="fbsd-$edition" ifconfig_em0=SYNCDHCP
# The VBoxVideo Xorg driver can disable the only monitor as GNOME switches
# from the greeter to its desktop. BIOS VESA keeps a visible framebuffer.
install -d /usr/local/etc/X11/xorg.conf.d
cat > /usr/local/etc/X11/xorg.conf.d/20-mvm-bios-video.conf <<'XORG'
Section "Device"
    Identifier "VirtualBox BIOS video"
    Driver "vesa"
EndSection
Section "Screen"
    Identifier "Desktop screen"
    Device "VirtualBox BIOS video"
    DefaultDepth 24
    SubSection "Display"
        Depth 24
        Modes "1024x768" "800x600"
    EndSubSection
EndSection
XORG
if ! grep -qs '^[^#]*[[:space:]]/proc[[:space:]]\+procfs' /etc/fstab; then
    printf 'proc\t/proc\tprocfs\trw\t0\t0\n' >> /etc/fstab
fi
case "$edition" in
  gnome)
    sysrc gdm_enable=YES xdm_enable=NO
    config=/usr/local/etc/gdm/custom.conf
    mkdir -p /usr/local/etc/gdm
    [ -f "$config" ] || printf '[daemon]\n' > "$config"
    sed -i '' '/^\[daemon\]$/a\
WaylandEnable=false\
InitialSetupEnable=false
' "$config"
    sh gdm.sh
    ;;
  xfce)
    sysrc xdm_enable=YES
    printf '%s\n' '#!/bin/sh' 'exec /usr/local/bin/dbus-run-session -- /usr/local/bin/startxfce4' > /home/desktop/.xsession
    ;;
  plasma)
    sysrc xdm_enable=YES
    test -x /usr/local/bin/startplasma-x11
    test -x /usr/local/bin/kwin_x11
    install -d /home/desktop/.config
    printf '[KSplash]\nEngine=none\nTheme=None\n' > /home/desktop/.config/ksplashrc
    printf '[Compositing]\nEnabled=false\n' > /home/desktop/.config/kwinrc
    install -m 755 plasma-session.sh /home/desktop/.xsession
    ;;
  cwm)
    sysrc xdm_enable=YES
    sh cwm/install.sh
    sh greeter.sh /usr/local/etc/X11/xdm
    ;;
  *) exit 1 ;;
esac
if [ -f /home/desktop/.xsession ]; then chmod 700 /home/desktop/.xsession; fi
chown -R "desktop:$(id -gn desktop)" /home/desktop
# Return to the normal graphical console after the temporary serial build stage.
sysrc -f /boot/loader.conf console=vidconsole autoboot_delay=2
# OpenSSH uses the first applicable setting.
{ printf 'PermitRootLogin no\nPasswordAuthentication yes\n'; cat /etc/ssh/sshd_config; } > /tmp/mvm-sshd
install -m 600 /tmp/mvm-sshd /etc/ssh/sshd_config
rm /tmp/mvm-sshd
sshd -t
pkg query '%n-%v' | sort > /var/db/mvm-packages
rm -f /etc/ssh/ssh_host_* /var/db/dhclient.leases.* /etc/hostid /var/db/dbus/machine-id /etc/machine-id
rm -rf /var/cache/nuageinit
sysrc -f /etc/rc.conf -x dumpdev || :
sync
