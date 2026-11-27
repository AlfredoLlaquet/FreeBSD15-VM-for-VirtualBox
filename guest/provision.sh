#!/bin/sh
set -eu
export PATH=/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin
cd /tmp/mvm-edition
edition=$1
sysrc dbus_enable=YES sshd_enable=YES nuageinit_enable=NO firstboot_pkg_upgrade_enable=NO
sysrc vboxguest_enable=YES vboxservice_enable=YES
sysrc hostname="fbsd-$edition" ifconfig_em0=SYNCDHCP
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
    install -d /usr/local/share/mvm/plasma-bin
    install -m 755 plasma-kwin.sh /usr/local/share/mvm/plasma-bin/kwin_wayland_wrapper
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
