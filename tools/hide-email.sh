#!/bin/sh
# Rewrite the author and committer address of EVERY commit, for publishing without a private address.
#
#   sh tools/hide-email.sh NEW_ADDRESS          e.g. 12345678+name@users.noreply.github.com
#
# Run it in a fresh copy BEFORE the first push: it changes every commit hash. The old history stays
# reachable under refs/original/ (and in any other copy you kept). Hashes quoted in the notes and logs
# are the old ones, so the script writes COMMITS.md, a table from old hash to new hash, and commits it.
set -e
[ -n "$1" ] || { echo "usage: sh tools/hide-email.sh NEW_ADDRESS"; exit 2; }
cd "$(git rev-parse --show-toplevel)"
[ -z "$(git status --porcelain)" ] || { echo "commit or stash your changes first"; exit 1; }
old=$(mktemp); new=$(mktemp)
git rev-list --reverse HEAD > "$old"
NEW="$1" FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f --env-filter '
  GIT_AUTHOR_EMAIL="$NEW"; GIT_COMMITTER_EMAIL="$NEW"; export GIT_AUTHOR_EMAIL GIT_COMMITTER_EMAIL' -- --all > /dev/null
git rev-list --reverse HEAD > "$new"
{
  echo "# Commit hashes before and after publication"
  echo
  echo "The history was rewritten once, before it was first published, to change the author address."
  echo "Hashes quoted in the notebooks, the logs and the \`.how\` files are the earlier ones."
  echo
  echo "| quoted in the notes | published | subject |"
  echo "|---|---|---|"
  paste "$old" "$new" | while read -r a b; do
    printf '| `%s` | `%s` | %s |\n' "$(echo "$a" | cut -c1-7)" "$(echo "$b" | cut -c1-7)" "$(git log -1 --format=%s "$b" | sed 's/|/\\|/g')"
  done
} > COMMITS.md
rm -f "$old" "$new"
git add COMMITS.md
GIT_AUTHOR_EMAIL="$1" GIT_COMMITTER_EMAIL="$1" git commit -q -m "Map of commit hashes before and after publication"
echo "done: $(git rev-list --count HEAD) commits now carry $1; see COMMITS.md"
