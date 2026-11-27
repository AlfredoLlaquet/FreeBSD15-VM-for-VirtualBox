#!/usr/bin/env bash
# A nested VirtualBox runner can abort inside the hypervisor's device lock.
# Retry only that host assertion. A guest or desktop failure remains an error.
set -euo pipefail
memory=$1
evidence=$2
shift 2
for attempt in 1 2 3; do
  if /usr/bin/python3 -u editions/check.py --system "$SYSTEM" --edition "$EDITION" --backend "$BACKEND" \
      --memory "$memory" --disk "$DISK" --evidence "$evidence" "$@"; then
    if (( attempt > 1 )); then
      echo "Completed on a fresh disk copy after $((attempt-1)) VirtualBox host assertion(s). The previous host logs are in the workflow evidence." >> "$evidence/verification.txt"
    fi
    exit 0
  fi
  if [[ $BACKEND != virtualbox || $attempt == 3 ]] || ! grep -Fq 'Guru Meditation -2701 (VERR_VMM_RING0_ASSERTION)' "$evidence/VBox.log"; then
    exit 1
  fi
  previous="$RUNNER_TEMP/host-retries/$(basename "$evidence")-$attempt"
  mkdir -p "$RUNNER_TEMP/host-retries"
  mv "$evidence" "$previous"
  echo "VirtualBox stopped with a ring-0 host assertion. Booting a fresh copy for attempt $((attempt+1))."
done
