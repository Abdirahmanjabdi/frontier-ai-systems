#!/usr/bin/env bash
# Tag and publish one day's release.
#
#   scripts/release_day.sh 2          # tags day-02 from main and pushes the tag
#   scripts/release_day.sh 2 --dry-run
#
# The pushed tag triggers .github/workflows/release.yml, which re-runs the checks and
# creates a GitHub Release whose notes are notes/daily/day-02.md.
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <day-number> [--dry-run]" >&2
  exit 2
fi

day=$(printf "%02d" "$((10#$1))")
dry_run=${2:-}
tag="day-${day}"
log="notes/daily/day-${day}.md"

cd "$(git rev-parse --show-toplevel)"

fail() { echo "release: $*" >&2; exit 1; }

[[ "$(git branch --show-current)" == "main" ]] || fail "switch to main first"
[[ -z "$(git status --porcelain)" ]] || fail "working tree is not clean"
git fetch --quiet origin main --tags
[[ "$(git rev-parse HEAD)" == "$(git rev-parse origin/main)" ]] || fail "main is not in sync with origin/main"
git rev-parse --quiet --verify "refs/tags/${tag}" >/dev/null && fail "${tag} already exists"
[[ -f "$log" ]] || fail "missing ${log} (copy notes/TEMPLATE.md)"
if grep -nE '<[a-z][^>]*>|YYYY-MM-DD|\bNN\b' "$log"; then
  fail "${log} still has template placeholders (lines above)"
fi

echo "release: running checks"
ruff check . && ruff format --check . && mypy && pytest -q

title=$(head -n 1 "$log" | sed 's/^# *//')
if [[ "$dry_run" == "--dry-run" ]]; then
  echo "release: dry run OK, would tag ${tag}: ${title}"
  exit 0
fi

git tag -a "$tag" -m "$title"
git push origin "$tag"
echo "release: pushed ${tag}. GitHub Actions will publish the release."
