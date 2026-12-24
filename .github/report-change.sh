#!/usr/bin/env bash
# Usage: report-change.sh <summary file>. Used by check-tern.yml.
set -euo pipefail
summary=$1; branch=tern-update; title="TERN has changed its ontology"
[ -f "$summary" ] || { echo "Nothing to report."; exit 0; }
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git switch --quiet -C "$branch"
git add index.html src
git commit --quiet -m "Update to TERN's latest ontology files"
if git fetch --quiet origin "$branch" 2>/dev/null && git diff --quiet FETCH_HEAD HEAD -- src/onto.json src/source.json; then
  echo "This change is already reported."; exit 0
fi
git push --quiet --force origin "HEAD:$branch"   # only this job writes to this branch
{ head -c 50000 "$summary"; echo; echo "The rebuilt page is on the branch [$branch](https://github.com/$GITHUB_REPOSITORY/compare/$branch?expand=1). Look it over, then merge it to publish."; } > "$summary.body"
open=$(gh issue list --state open --limit 100 --json number,title --jq "[.[] | select(.title == \"$title\")][0].number // empty")
if [ -n "$open" ]; then gh issue comment "$open" --body-file "$summary.body"; else gh issue create --title "$title" --body-file "$summary.body"; fi
