#!/bin/sh
# Plasma 6.8 runs on Wayland. The full-screen X11 output gives KWin a
# display on VirtualBox BIOS graphics without a hardware DRM device.
set -eu
export XDG_RUNTIME_DIR="/var/run/user/$(id -u)"
if [ ! -d "$XDG_RUNTIME_DIR" ]; then
    XDG_RUNTIME_DIR=$(mktemp -d "/tmp/plasma-$(id -u).XXXXXXXX")
fi
export MVM_X11_DISPLAY="$DISPLAY" MVM_X11_AUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"
size=$(xdpyinfo | awk '/dimensions:/ {print $2; exit}')
export MVM_WIDTH="${size%x*}" MVM_HEIGHT="${size#*x}"
export PATH="/usr/local/share/mvm/plasma-bin:$PATH"
export LIBGL_ALWAYS_SOFTWARE=1 XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true
exec /usr/local/bin/dbus-run-session -- /usr/local/bin/startplasma-wayland
