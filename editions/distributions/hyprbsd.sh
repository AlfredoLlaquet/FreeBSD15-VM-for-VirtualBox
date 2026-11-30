#!/bin/sh
# Installed as /etc/rc.local only on the temporary installer CD.
exec >/dev/ttyu0 2>&1
(
    set -eu
    export PATH=/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin
    test "$(diskinfo -s /dev/ada0)" = VMTargetDisk
    test ! -e /dev/ada0p1
    umask 077
    cat >/tmp/hyprbsd-vm.conf <<'CONFIG'
disk_serial=VMTargetDisk
erase=no
encrypt=no
hostname=hyprbsd
timezone=Etc/UTC
keymap=us.kbd
keyboard=us
username=desktop
fullname=Desktop
user_password=OpenSesame
root_password=CheckOut_TheCrumbs.org
network=dhcp
pool=hyprbsd
CONFIG
    /usr/local/libexec/hyprbsd/install -c /tmp/hyprbsd-vm.conf
    rm /tmp/hyprbsd-vm.conf
    mkdir -p /tmp/installed
    zpool import -N -R /tmp/installed hyprbsd
    zfs mount hyprbsd/ROOT/default
    test -x /tmp/installed/usr/local/bin/Hyprland
    test -x /tmp/installed/usr/local/bin/hyprbsd
    ls /tmp/installed/boot/modules
    cat /tmp/installed/etc/rc.conf
    ls /tmp/installed/usr/local/share/wayland-sessions
    zpool export hyprbsd
)
status=$?
echo "VDI_STAGE=$status"
sync
/sbin/shutdown -p now
