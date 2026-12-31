#!/bin/bash
# bash engine/host.sh YYYY-MM-DD a.mp4 b.mp4 ...
# Puts ONLY these files on the throwaway branch "media" (history replaced each time, so the repo stays small) and prints public URLs.
set -e
D=$1; shift; R=$(git rev-parse --show-toplevel); O=$(git remote get-url origin); T=$(mktemp -d)
for f in "$@"; do mkdir -p "$T/$D"; cp "$f" "$T/$D/"; done
cd "$T"; git init -q -b media; git config user.name "$(git -C "$R" log -1 --format=%an)"; git config user.email "$(git -C "$R" log -1 --format=%ae)"
git add .; git commit -qm "Media $D"; git push -q --force "$O" media:media
sleep 5
for f in "$@"; do U=https://raw.githubusercontent.com/martirsriude-bot/history-videos/media/$D/$(basename "$f"); echo "$(curl -sIL -o /dev/null -w '%{http_code}' "$U") $U"; done
