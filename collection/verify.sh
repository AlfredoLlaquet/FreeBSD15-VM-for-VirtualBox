#!/usr/bin/env bash
# The VirtualBox harness attaches its own disposable copy, even on a retry.
set -euo pipefail

edition=${1:?Specify the edition.}
disk=$(realpath -e -- "${2:?Specify the extracted VDI.}")
evidence=$(realpath -m -- "${3:?Specify a directory for the test results.}")
test -f "$disk"
# The printed guide and the test must describe the same hardware. These seven
# machines use BIOS, 128 MB of video memory and the FreeBSD template.
profile=$(jq -ce --arg key "$edition" '.[$key] |
    select(.os == "FreeBSD" and .efi == false and .video == 128)' collection/editions.json)
memory=$(jq -er '.memory' <<< "$profile")
MVM_TEST_CPUS=$(jq -er '.processors' <<< "$profile")
MVM_TEST_GRAPHICS=$(jq -er '.graphics' <<< "$profile")
export MVM_TEST_CPUS MVM_TEST_GRAPHICS

options=()
if [[ $# -eq 4 && $4 == --lower-memory && $memory == 6144 ]]; then
  memory=4096
  options=(--smoke)
elif [[ $# -ne 3 ]]; then
  echo "Only GNOME and Plasma have a separate --lower-memory test." >&2
  exit 1
fi

if [[ ${COLLECTION_HOST_READY:-0} != 1 ]]; then
  bash editions/host.sh
fi
if ! VBoxManage --version 2>/dev/null | grep -q '^7\.2\.22r' || [[ ! -w /dev/vboxdrv ]]; then
  bash editions/vbox-host.sh
fi

verify_desktop() {
  case "$edition" in
    ghostbsd|nomadbsd|hellosystem)
      /usr/bin/python3 -u editions/distributions/verify.py "$edition" "$disk" "$evidence" "$memory" ;;
    *)
      /usr/bin/python3 -u editions/check.py --system FreeBSD --edition "$edition" \
        --backend virtualbox --memory "$memory" --disk "$disk" --evidence "$evidence" "${options[@]}" ;;
  esac
}

for attempt in 1 2 3; do
  if verify_desktop; then
    for result in verification.txt desktop.png PACKAGES.txt; do
      test -s "$evidence/$result"
    done
    if [[ $# -eq 3 ]]; then
      test -s "$evidence/terminal.png"
    fi
    case "$edition" in
      xfce|gnome|cwm|plasma) test -s "$evidence/before-login.png" ;;
    esac
    {
      echo "VirtualBox $(VBoxManage --version) verified the desktop with $memory MB of memory."
      echo "Verified virtual processors: $MVM_TEST_CPUS"
      echo "The machine used BIOS, $MVM_TEST_GRAPHICS, 128 MB of video memory, USB Tablet, SATA port 0 and NAT."
      echo "The test ran with 3D acceleration disabled."
      if (( attempt > 1 )); then
        echo "VirtualBox reported a device lock error. Attempt $attempt passed on a new copy with the same settings."
      fi
    } >> "$evidence/verification.txt"
    exit 0
  fi
  # Retry only a known failure of the nested host. Keep the published processor count.
  if (( attempt == 3 )) || ! grep -Fq 'Guru Meditation -2701 (VERR_VMM_RING0_ASSERTION)' "$evidence/VBox.log"; then
    exit 1
  fi
  mkdir -p "$RUNNER_TEMP/host-retries"
  mv "$evidence" "$RUNNER_TEMP/host-retries/$(basename "$evidence")-$attempt"
done
