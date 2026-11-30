#!/usr/bin/env bash
# A prerelease offers the archive and, when it fits in one release asset,
# the same VDI as a direct public download.
set -euo pipefail
export GH_REPO="$GITHUB_REPOSITORY"
cd "$RUNNER_TEMP/archive"
sha256sum -c parts.sha256
sha256sum -c VDI.sha256
name=$(basename "$DISK" .vdi)
tag="development-$EDITION-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
parts=("$name".7z.*)
files=("${parts[@]}")
direct=
if (( $(stat -c %s "$DISK") < 2 * 1024 * 1024 * 1024 )); then
  direct="$name.vdi"
  files+=("$direct")
fi
notes="$RUNNER_TEMP/notes.md"
{
  if [[ -n $direct ]]; then
    echo "Download \`$direct\` to attach the disk directly in VirtualBox. For a smaller transfer, use the archive below."
    echo
  fi
  if (( ${#parts[@]} == 1 )); then
    echo "Open \`${parts[0]}\` with 7-Zip to extract \`$name.vdi\`."
  else
    echo "Download all ${#parts[@]} numbered archive parts into one folder. Opening the first part extracts \`$name.vdi\`."
  fi
  echo
  echo "[VirtualBox setup and first sign-in](https://github.com/$GITHUB_REPOSITORY/blob/development/README.md#set-up-virtualbox)"
  echo
  echo 'The archive contains one virtual hard disk. SHA-256 values follow.'
  echo
  echo '```text'
  cat parts.sha256 VDI.sha256
  echo '```'
  echo
  echo "Tested at commit \`$GITHUB_SHA\`."
  echo
  echo "[Installation run](https://github.com/$GITHUB_REPOSITORY/actions/runs/$PREPARE_RUN) · [VirtualBox verification](https://github.com/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID)"
} > "$notes"
# A separate local trial of the same bytes can reuse their public prerelease.
previous=$(gh api --paginate "repos/$GITHUB_REPOSITORY/releases?per_page=50" |
  jq -sr --arg prefix "development-$EDITION-" --arg vdi "$(cat VDI.sha256)" --arg direct "$direct" '
    [.[][] | select(.prerelease and (.draft | not) and (.tag_name | startswith($prefix))) |
     select($direct == "" or (.immutable | not) or any(.assets[]; .name == $direct)) |
     select(((.body // "") | split("\n") | index($vdi)) != null)] | first.tag_name // empty')
if [[ -n $previous ]]; then
  tag=$previous
  if [[ -n $direct ]] && ! gh release view "$tag" --json assets |
      jq -e --arg name "$direct" 'any(.assets[]; .name == $name)' >/dev/null; then
    gh release upload "$tag" "$direct"
  fi
else
  gh release create "$tag" --draft --prerelease --target "$GITHUB_REF_NAME" --title "$name for VirtualBox" --notes-file "$notes" "${files[@]}"
fi
rid=$(gh release view "$tag" --json databaseId --jq .databaseId)
gh api --paginate "repos/$GITHUB_REPOSITORY/releases/$rid/assets" --jq '.[] | [.name,.size,.digest] | @tsv' | sort > "$RUNNER_TEMP/uploaded.tsv"
for file in "${files[@]}"; do
  printf '%s\t%s\tsha256:%s\n' "$file" "$(stat -c %s "$file")" "$(sha256sum "$file" | cut -d' ' -f1)"
done | sort > "$RUNNER_TEMP/expected.tsv"
diff -u "$RUNNER_TEMP/expected.tsv" "$RUNNER_TEMP/uploaded.tsv"
if [[ -z $previous ]]; then
  gh release edit "$tag" --draft=false --prerelease --latest=false
fi
gh release view "$tag" --json url --jq .url
