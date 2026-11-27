#!/bin/sh
# Start the complete packaged X11 Plasma session on the VirtualBox BIOS framebuffer.
set -eu
if [ -z "${XDG_RUNTIME_DIR:-}" ] || [ ! -d "$XDG_RUNTIME_DIR" ]; then
    runtime=$(mktemp -d "/tmp/plasma-$(id -u).XXXXXXXX")
    XDG_RUNTIME_DIR=$runtime
    export XDG_RUNTIME_DIR
    trap 'rm -rf "$runtime"' EXIT
fi
export XDG_SESSION_TYPE=x11 LIBGL_ALWAYS_SOFTWARE=1
/usr/local/bin/ck-launch-session /usr/local/bin/dbus-run-session -- /usr/local/bin/startplasma-x11
