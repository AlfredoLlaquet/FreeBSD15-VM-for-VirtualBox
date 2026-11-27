#!/bin/sh
set -eu
export DISPLAY="$MVM_X11_DISPLAY" XAUTHORITY="$MVM_X11_AUTHORITY"
exec /usr/local/bin/kwin_wayland_wrapper --x11-display "$DISPLAY" \
    --width "$MVM_WIDTH" --height "$MVM_HEIGHT" --fullscreen true "$@"
