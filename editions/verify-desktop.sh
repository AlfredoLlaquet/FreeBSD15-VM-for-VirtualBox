#!/usr/bin/env bash
# A nested VirtualBox runner can abort inside the hypervisor's device lock.
# Retry only that host assertion. A guest or desktop failure remains an error.
set -euo pipefail
memory=$1
evidence=$2
shift 2
initial=2
if [[ -s $RUNNER_TEMP/verified-desktop-cpus ]]; then initial=$(cat "$RUNNER_TEMP/verified-desktop-cpus"); fi
export MVM_TEST_CPUS="$initial"
for attempt in 1 2 3; do
  if /usr/bin/python3 -u editions/check.py --system "$SYSTEM" --edition "$EDITION" --backend "$BACKEND" \
      --memory "$memory" --disk "$DISK" --evidence "$evidence" "$@"; then
    echo "Verified virtual processors: $MVM_TEST_CPUS" >> "$evidence/verification.txt"
    if [[ ${1:-} != --smoke ]]; then
      printf '%s\n' "$MVM_TEST_CPUS" > "$RUNNER_TEMP/verified-desktop-cpus"
    fi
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
  # Some nested Intel runners reach a two-vCPU VirtualBox device lock assertion.
  # Certify the one-vCPU profile on the same host and report it in the release.
  export MVM_TEST_CPUS=1
  echo "VirtualBox stopped inside its device lock. Booting a fresh one-vCPU copy for attempt $((attempt+1))."
done
