#!/usr/bin/env bash
# A prerelease contains only the numbered parts of the disk. Their expected
# lengths and hashes go in the release notes, where readers can check them.
set -euo pipefail
export GH_REPO="$GITHUB_REPOSITORY"
cd "$RUNNER_TEMP/archive"
sha256sum -c parts.sha256
sha256sum -c VDI.sha256
name=$(basename "$DISK" .vdi)
tag="development-$EDITION-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
parts=("$name".7z.*)
notes="$RUNNER_TEMP/notes.md"
{
  echo "Download all ${#parts[@]} numbered archive parts into one folder. Opening the first part extracts \`$name.vdi\`."
  echo
  echo "[VirtualBox setup and first sign-in](https://github.com/$GITHUB_REPOSITORY/blob/development/README.md#set-up-virtualbox)"
  echo
  echo 'The archive contains one virtual hard disk. SHA-256 values follow.'
  echo
  echo '```text'
  cat parts.sha256 VDI.sha256
  echo '```'
  echo
  echo "[Installation run](https://github.com/$GITHUB_REPOSITORY/actions/runs/$PREPARE_RUN) · [VirtualBox verification](https://github.com/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID)"
} > "$notes"
gh release create "$tag" --draft --prerelease --target "$GITHUB_SHA" --title "$name for VirtualBox" --notes-file "$notes" "${parts[@]}"
rid=$(gh release view "$tag" --json databaseId --jq .databaseId)
gh api --paginate "repos/$GITHUB_REPOSITORY/releases/$rid/assets" --jq '.[] | [.name,.size,.digest] | @tsv' | sort > "$RUNNER_TEMP/uploaded.tsv"
for part in "${parts[@]}"; do
  printf '%s\t%s\tsha256:%s\n' "$part" "$(stat -c %s "$part")" "$(sha256sum "$part" | cut -d' ' -f1)"
done | sort > "$RUNNER_TEMP/expected.tsv"
diff -u "$RUNNER_TEMP/expected.tsv" "$RUNNER_TEMP/uploaded.tsv"
gh release edit "$tag" --draft=false --prerelease --latest=false
gh release view "$tag" --json url --jq .url
