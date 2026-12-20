#!/usr/bin/env bash
# Run from lanlet-kit/ after npm ci, with a verified CLI and Chromium available.
set -euo pipefail
cli=$(realpath "${1:?Pass the verified Lanlet CLI path}")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
deliver() { node scripts/deliver.js "$1" "$work/$2.lanlet" --cli "$cli" "${@:3}"; }

deliver examples/astro-v1 first --scenario first.json
deliver examples/astro updated --scenario update.json --previous "$work/first.lanlet"
(
  cd "$work"
  sha256sum --check <<'SHA'
8ec213e95b342b1083d961c7c432c1d51f0a8ae0212ffa0dbf0b42df7a989333  first.lanlet
0b91dbb1753b29200b3250af5d3545f3f0d0b510af8713f433ce7bcefceb6e37  updated.lanlet
SHA
)

cp -r examples/astro "$work/site"
expect_rejection() {
  if deliver "$work/site" blocked --scenario first.json 2>"$work/error"; then
    echo "Unexpected delivery: $1" >&2
    exit 1
  fi
  grep -F "$1" "$work/error"
  test ! -e "$work/blocked.lanlet"
}
mkdir -p "$work/site/assets/old-library"
for marker in node-identity.json STORE.LOCK pack-access.json personal-desktop.json; do
  echo '{}' >"$work/site/assets/old-library/$marker"
  expect_rejection "Move the Lanlet data library outside the Web output"
  rm "$work/site/assets/old-library/$marker"
done
rm "$work/site/assets/orbit.svg" "$work/site/assets/quiz.js"
expect_rejection "missing resource: assets/orbit.svg"
grep -F "missing resource: assets/quiz.js" "$work/error"
