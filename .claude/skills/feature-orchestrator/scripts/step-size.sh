#!/usr/bin/env bash
# Measures everything changed since the branch left main, committed or not,
# against the step limits. Untracked files are included because `git diff`
# leaves them out.
#
# Usage: step-size.sh [base]   Measures from <base> instead of main, for a branch
# that holds several steps.
set -euo pipefail

MAX_FILES=10
MAX_LINES=300

cd "$(git rev-parse --show-toplevel)"

base="$(git merge-base "${1:-main}" HEAD)"

exclude=(':(exclude,glob)**/uv.lock' ':(exclude,glob)**/package-lock.json')

{
  git diff "$base" --no-renames --numstat -- . "${exclude[@]}"
  git ls-files --others --exclude-standard -z -- . "${exclude[@]}" |
    while IFS= read -r -d '' file; do
      # --no-index exits with 1 when the files differ, which is always here.
      git diff --no-index --numstat -- /dev/null "$file" || true
    done
} | awk -v max_files="$MAX_FILES" -v max_lines="$MAX_LINES" '
  { files++; added += $1; deleted += $2; print }
  END {
    lines = added + deleted
    printf "\nfiles: %d/%d\nlines: %d/%d (+%d -%d)\n", files, max_files, lines, max_lines, added, deleted
    if (files > max_files || lines > max_lines) { print "OVER LIMIT"; exit 1 }
  }'
