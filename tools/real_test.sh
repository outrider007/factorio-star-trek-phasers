#!/usr/bin/env bash
# Runs the built mod in the real, official headless servers of Factorio 2.0 and 2.1 (all four runs in parallel, ~10 s):
# loads it, fires every weapon (tools/real_test/control.lua), each with and without a Space Exploration stand-in
# (an empty mod of that name, enough to run prototypes/compat.lua; it is NOT a test with the real SE).
# Servers are downloaded once to ~/.cache/factorio-headless.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CACHE="$HOME/.cache/factorio-headless"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
VERSIONS=("2.0.77" "2.1.28")
python3 "$ROOT/tools/build.py" --out "$TMP/zips" >/dev/null

run() { # version variant
  local v=$1 variant=$2 major=${1%.*} d="$TMP/$1-$2" game="$CACHE/$1"
  mkdir -p "$d/mods/zz-fazery-test"
  printf '[path]\nread-data=%s/data\nwrite-data=%s\n' "$game" "$d" > "$d/config.ini"
  python3 - "$TMP/zips" "$major" "$d/mods" <<'P'
import glob, json, shutil, sys, zipfile
for z in glob.glob(sys.argv[1] + "/*.zip"):
    with zipfile.ZipFile(z) as f:
        info = json.loads(f.read(next(n for n in f.namelist() if n.count("/") == 1 and n.endswith("/info.json"))))
    if info["factorio_version"] == sys.argv[2]: shutil.copy(z, sys.argv[3])
P
  cp "$ROOT/tools/real_test/control.lua" "$d/mods/zz-fazery-test/"
  # the game refuses the test's stand-in shooter as damage dealer, so this copy names the real character
  sed 's/local by = source.valid and source or nil/local by = REAL/' "$ROOT/scripts/modes.lua" > "$d/mods/zz-fazery-test/modes_t.lua"
  grep -q 'by = REAL' "$d/mods/zz-fazery-test/modes_t.lua" || { echo "FAIL $v $variant: modes.lua changed, fix the patch in real_test.sh"; return 1; }
  echo "{\"name\":\"zz-fazery-test\",\"version\":\"0.0.1\",\"title\":\"t\",\"author\":\"t\",\"factorio_version\":\"$major\",\"dependencies\":[\"base\",\"star-trek-phasers\"]}" > "$d/mods/zz-fazery-test/info.json"
  if [ "$variant" = se ]; then
    mkdir "$d/mods/space-exploration"
    echo "{\"name\":\"space-exploration\",\"version\":\"0.7.99\",\"title\":\"t\",\"author\":\"t\",\"factorio_version\":\"$major\"}" > "$d/mods/space-exploration/info.json"
  fi
  echo '{"mods":[{"name":"space-age","enabled":false},{"name":"quality","enabled":false},{"name":"elevated-rails","enabled":false},{"name":"recycler","enabled":false}]}' > "$d/mods/mod-list.json"
  local bin=("$game/bin/x64/factorio" --config "$d/config.ini" --mod-directory "$d/mods")
  { timeout 60 "${bin[@]}" --create "$d/t.zip" && timeout 60 "${bin[@]}" --benchmark "$d/t.zip" --benchmark-ticks 320; } > "$d/log" 2>&1 || true
  if grep -q 'TEST END' "$d/log" && ! grep -q 'TEST FAIL' "$d/log"; then
    echo "OK   $v $variant: $(grep -c 'TEST PASS' "$d/log") checks passed"
  else
    echo "FAIL $v $variant"; grep -E 'TEST FAIL|[Ee]rror|data.*lua:' "$d/log" | head -8; return 1
  fi
}

for v in "${VERSIONS[@]}"; do
  if [ ! -x "$CACHE/$v/bin/x64/factorio" ]; then
    mkdir -p "$TMP/dl" "$CACHE"
    curl -sfL "https://factorio.com/get-download/$v/headless/linux64" | tar xJ -C "$TMP/dl"
    mv "$TMP/dl/factorio" "$CACHE/$v"
  fi
done
pids=()
for v in "${VERSIONS[@]}"; do for variant in plain se; do run "$v" "$variant" & pids+=($!); done; done
rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
exit $rc
