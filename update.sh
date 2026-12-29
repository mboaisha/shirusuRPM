#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
spec=shirusu.spec
upstream=https://github.com/MezaCode/shirusu.git

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone -q --depth 1 --branch main "$upstream" "$tmp"

new=$(git -C "$tmp" rev-parse HEAD)
old=$(awk '$1=="%global" && $2=="commit" {print $3}' "$spec")
if [[ $new == "$old" ]]; then
    echo "Already up to date ($old)"
    exit 0
fi

date=$(TZ=UTC git -C "$tmp" log -1 --format=%cd --date=format-local:%Y%m%d%H%M)
version=$(sed -n 's/^version = "\(.*\)"/\1/p' "$tmp/Cargo.toml" | head -n1)
[[ $version =~ ^[0-9]+(\.[0-9]+)*$ ]] || { echo "Unexpected version: '$version'" >&2; exit 1; }

who=$(sed -n '/^%changelog/,$ s/^\* [A-Za-z]* [A-Za-z]* [0-9]* [0-9]* \(.*>\).*/\1/p' "$spec" | head -n1)
today=$(LC_ALL=C date -u '+%a %b %d %Y')
full="$version^$date.git${new:0:7}"

awk -v commit="$new" -v date="$date" -v version="$version" \
    -v entry="* $today $who - $full-1" '
    $1=="%global" && $2=="commit"     { sub(/[^ ]+$/, commit) }
    $1=="%global" && $2=="commitdate" { sub(/[^ ]+$/, date) }
    /^Version:/                       { sub(/[0-9][0-9.]*\^/, version "^") }
    /^Release:/                       { sub(/[0-9]+/, "1") }
    { print }
    /^%changelog/                     { print entry; print "- Update to " substr(commit, 1, 7) "\n" }
' "$spec" > "$tmp/new.spec"
cat "$tmp/new.spec" > "$spec"
echo "Updated to $full"
