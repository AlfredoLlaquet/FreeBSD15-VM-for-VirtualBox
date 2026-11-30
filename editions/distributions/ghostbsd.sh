# Runs inside the disposable FreeBSD builder. Only ada1 is the new blank disk.
set -eu
test "$(diskinfo -s /dev/ada1)" = "VMTargetDisk"
test ! -e /dev/ada1p1
mkdir -p /media/ghost /mnt/guest
mount_cd9660 /dev/iso9660/GHOSTBSD /media/ghost
test -s /media/ghost/data/system.img
gpart create -s gpt ada1
gpart add -a 4k -s 512k -t freebsd-boot ada1
gpart add -a 1m -t freebsd-zfs -l ghostroot ada1
zpool create -o ashift=12 -o cachefile=none -R /mnt/guest -m none ghostroot /dev/gpt/ghostroot
zfs create -o mountpoint=none ghostroot/ROOT
zfs receive -u -o canmount=noauto -o mountpoint=/ ghostroot/ROOT/default < /media/ghost/data/system.img
zpool set bootfs=ghostroot/ROOT/default ghostroot
zfs mount ghostroot/ROOT/default
root=/mnt/guest
test -x "$root/usr/local/bin/mate-session"
gpart bootcode -b "$root/boot/pmbr" -p "$root/boot/gptzfsboot" -i 1 ada1
mount -t devfs devfs "$root/dev"
chroot "$root" /bin/sh <<'GUEST'
set -eu
export PATH=/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin
sysrc -f /boot/loader.conf zfs_load=YES console=vidconsole
printf '%s\n' 'vfs.root.mountfrom="zfs:ghostroot/ROOT/default"' >> /boot/loader.conf
sysrc hostname=ghostbsd ifconfig_em0=SYNCDHCP zfs_enable=YES dbus_enable=YES lightdm_enable=YES
# Install Station normally clears the live account and hands off to Setup Station.
# The disk already has its everyday account, so start the installed MATE session.
rm -f /etc/rc.conf.d/install_station /etc/rc.conf.d/initial_setup /root/.xinitrc
sysrc -f /etc/rc.conf.d/install_station install_station_enable=NO
sysrc -f /etc/rc.conf.d/initial_setup initial_setup_enable=NO
# The live hardware detector removes the VESA driver in a VirtualBox guest.
# This disk uses a fixed BIOS/VMSVGA display on every boot.
sysrc -f /etc/rc.conf.d/xconfig xconfig_enable=NO
test -n "$(find /usr/local/lib -name vesa_drv.so -print -quit)"
mkdir -p /etc/X11
cat > /etc/X11/xorg.conf <<'DISPLAY'
Section "Device"
    Identifier "VirtualBox BIOS display"
    Driver "vesa"
EndSection
Section "Screen"
    Identifier "MATE display"
    Device "VirtualBox BIOS display"
    DefaultDepth 24
    SubSection "Display"
        Depth 24
        Modes "1024x768" "800x600"
    EndSubSection
EndSection
DISPLAY
if pw usershow ghostbsd >/dev/null 2>&1; then pw userdel ghostbsd -r; fi
pw useradd desktop -c "Desktop" -m -s /bin/sh -G wheel,operator,video -k /usr/share/skel
printf '%s\n' OpenSesame | pw usermod desktop -h 0
printf '%s\n' CheckOut_TheCrumbs.org | pw usermod root -h 0
conf=/usr/local/etc/lightdm/lightdm.conf
sed -i '' '/^autologin-user=/d; /^autologin-session=/d' "$conf"
mkdir -p /usr/local/etc/lightdm/lightdm.conf.d
printf '%s\n' '[Seat:*]' 'user-session=mate' 'autologin-session=mate' 'autologin-user=desktop' 'autologin-user-timeout=0' > /usr/local/etc/lightdm/lightdm.conf.d/90-vm.conf
schema=/usr/local/share/glib-2.0/schemas
rm -f "$schema/99_ghostbsd_live.gschema.override"
glib-compile-schemas "$schema"
rm -f /etc/ssh/ssh_host_* /etc/hostid /var/db/dbus/machine-id /var/db/dhclient.leases.*
cat /etc/version
GUEST
umount "$root/dev"
# The received live snapshot predates the installed account.
if zfs list -t snapshot ghostroot/ROOT/default@clean >/dev/null 2>&1; then
    zfs destroy ghostroot/ROOT/default@clean
fi
zpool export ghostroot
