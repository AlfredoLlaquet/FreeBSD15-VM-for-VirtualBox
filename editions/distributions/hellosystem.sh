#!/bin/sh
# The upstream live-boot hook calls this file once, before /etc/rc.
set -eu
if [ "${1:-}" != install ]; then
    echo "helloSystem live installer hook" > /dev/cuau0
    cp "$0" /tmp/vdi-install.sh
    sysrc slim_enable=NO
    cat > /etc/rc.local <<'BOOT'
#!/bin/sh
exec > /dev/cuau0 2>&1
/bin/sh /tmp/vdi-install.sh install
status=$?
echo "VDI_STAGE=$status"
sync
/sbin/shutdown -p now
BOOT
    exit 0
fi

export PATH=/sbin:/bin:/usr/sbin:/usr/bin:/usr/local/sbin:/usr/local/bin
test "$(diskinfo -s /dev/ada0)" = VMTargetDisk
test -d /media/.uzip/System/Filer.app
if gpart show ada0 >/dev/null 2>&1; then
    echo "Installation requires an empty target disk" >&2
    exit 1
fi
export INSTALLER_DEVICE=ada0 INSTALLER_DISABLE_SWAP=YES INSTALLER_ENABLE_SSH=NO
export INSTALLER_USERNAME=desktop INSTALLER_USER_PASSWORD=OpenSesame
export INSTALLER_FULLNAME="Desktop User" INSTALLER_HOSTNAME=hello-vm INSTALLER_TIMEZONE=UTC
if ! /usr/local/bin/furybsd-install > /tmp/native-installer.log 2>&1; then
    tail -70 /tmp/native-installer.log
    tail -30 /tmp/bsdinstall_log 2>/dev/null || true
    exit 1
fi
test -x /mnt/System/Filer.app/Filer
test -x /mnt/System/Menu.app/Menu
test -e /mnt/boot/kernel/kernel -o -e /mnt/boot/kernel/kernel.gz
chroot /mnt id desktop
printf '%s\n' 'CheckOut_TheCrumbs.org' | chroot /mnt pw usermod root -h 0
# The live installer runs without X. Enable the installed graphical login.
sysrc -R /mnt slim_enable=YES ifconfig_em0=DHCP
sed -i '' '/^monkey_patch=/d' /mnt/boot/loader.conf
# Use the same preferences the native Language and Welcome applications save.
mkdir -p /mnt/usr/local/var/localize /mnt/home/desktop/.config/hello
printf '%s\n' 'LANG="en_US.UTF-8"' 'MM_CHARSET="UTF-8"' 'TZ="UTC"' > /mnt/usr/local/var/localize/include
touch /mnt/home/desktop/.config/hello/.helloSetupDone
# Keep helloSystem's KWin window manager on the VM's unaccelerated X11 display.
chroot /mnt /usr/local/bin/kwriteconfig5 --file /home/desktop/.config/kwinrc \
    --group Compositing --key Enabled --type bool false
grep -qx 'Enabled=false' /mnt/home/desktop/.config/kwinrc
chroot /mnt chown -R desktop /home/desktop/.config
gpart show ada0
zpool status
umount /mnt/dev
zpool export zroot
