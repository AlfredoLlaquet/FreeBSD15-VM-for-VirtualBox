#!/usr/bin/env bash
# Use a preparation run from this repository and branch. A failed sibling
# edition does not invalidate an archive that already passed its own checks.
set -euo pipefail
repo=${GITHUB_REPOSITORY:?}
branch=${GITHUB_REF_NAME:?}
name=disk-${EDITION:?}
id=${SOURCE_RUN:-}
has_disk() {
  jq -e --arg name "$name" 'any(.artifacts[]; .name == $name and (.expired | not))' >/dev/null
}
if [[ -z $id ]]; then
  runs=$(gh api --method GET "repos/$repo/actions/runs" -f branch="$branch" -F per_page=100)
  candidates=$(jq -r '.workflow_runs[] |
    select(.path == ".github/workflows/distributions.yml" and .conclusion != "skipped") | .id' <<< "$runs")
  for candidate in $candidates; do
    assets=$(gh api "repos/$repo/actions/runs/$candidate/artifacts")
    if has_disk <<< "$assets"; then
      id=$candidate
      break
    fi
  done
  if [[ -z $id ]]; then
    echo "No completed $EDITION disk is available on $branch. Supply its installation run to wait for a build in progress." >&2
    exit 1
  fi
fi
[[ $id =~ ^[0-9]+$ ]]
run=$(gh api "repos/$repo/actions/runs/$id")
jq -e --arg branch "$branch" --arg repo "$repo" '
  .head_branch == $branch and .head_repository.full_name == $repo and
  .path == ".github/workflows/distributions.yml"' <<< "$run" >/dev/null
echo "Reading $name from installation run $id"
mkdir -p "$RUNNER_TEMP/archive"
for ((attempt=0; attempt<120; attempt++)); do
  assets=$(gh api "repos/$repo/actions/runs/$id/artifacts")
  if has_disk <<< "$assets"; then
    gh run download "$id" --name "$name" --dir "$RUNNER_TEMP/archive"
    cd "$RUNNER_TEMP/archive"
    disks=(*.vdi)
    [[ ${#disks[@]} = 1 && -f ${disks[0]} ]]
    disk=${disks[0]}
    recorded=$(cat SHA256SUMS)
    actual=$(sha256sum -- "$disk")
    if [[ $recorded != "$actual" ]]; then
      echo "The downloaded installation does not match its recorded disk name and checksum." >&2
      exit 1
    fi
    printf 'DISK=%s\nPREPARE_RUN=%s\n' "$PWD/$disk" "$id" >> "$GITHUB_ENV"
    exit 0
  fi
  jobs=$(gh api "repos/$repo/actions/runs/$id/jobs")
  if jq -e --arg name "prepare ($EDITION)" 'any(.jobs[]; .name == $name and .status == "completed" and .conclusion != "success")' <<< "$jobs" >/dev/null; then
    echo "The $EDITION installation job failed in run $id." >&2
    exit 1
  fi
  if [[ $(gh api "repos/$repo/actions/runs/$id" --jq .status) == completed ]]; then
    echo "Installation run $id has no live $name artifact." >&2
    exit 1
  fi
  sleep 30
done
exit 1
