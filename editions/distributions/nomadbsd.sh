# Runs in the helper guest while the newly expanded NomadBSD disk is offline.
set -eu
test "$(diskinfo -s /dev/ada1)" = "VMTargetDisk"
glabel status | awk '$1 == "label/nomadroot" && $3 ~ /^ada1s/ { ok=1 } END { exit !ok }'
mkdir -p /mnt/guest
mount /dev/label/nomadroot /mnt/guest
test -x /mnt/guest/usr/libexec/nomadbsd-setup
test ! -e /mnt/guest/etc/rc.local
cat > /mnt/guest/etc/rc.local <<'FIRSTBOOT'
#!/bin/sh
# This one-time file runs on the NomadBSD disk during construction.
exec >/dev/ttyu0 2>&1
(
    set -eu
    export PATH=/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin
    /usr/libexec/nomadbsd-setup commit <<'SETTINGS'
cfg_locale=en_US
cfg_timezone=Etc/UTC
cfg_shell=sh
cfg_editor=vi
cfg_kbdlayout=us
cfg_kbdvariant=
cfg_xkbdlayouts=
cfg_password=OpenSesame
cfg_enc_password=
SETTINGS
    test -d /home/nomad/.config
    mount | grep ' on /data '
    printf '%s\n' CheckOut_TheCrumbs.org | pw usermod root -h 0
    sysrc ifconfig_em0=SYNCDHCP
    rm -f /etc/rc.local /etc/ssh/ssh_host_* /etc/hostid /var/db/dbus/machine-id /var/db/dhclient.leases.*
)
status=$?
echo "VDI_STAGE=$status"
sync
/sbin/shutdown -p now
FIRSTBOOT
chmod 755 /mnt/guest/etc/rc.local
umount /mnt/guest
