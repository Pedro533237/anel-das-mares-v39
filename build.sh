#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 dependencies.py
if [[ "${1:-}" == "--rebuild" ]]; then python3 biomas56.py; python3 banhado57.py; python3 picos58.py; python3 dappled59.py; fi
python3 tests/regression.py
. ./classpath.sh
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for part in src audit; do
  mkdir -p "$out/$part"
  "$JAVA" -jar .deps/ecj.jar -25 -proc:none -warn:none -cp "$CP${SEP:-:}$FP" -d "$out/$part" "$part"
done
cp -R resources/. "$out/src/"
cp -R audit-data/. "$out/audit/"
mkdir -p .build/mods
(cd "$out/src" && zip -q -r ../Anel_das_Mares_v59.jar .)
(cd "$out/audit" && zip -q -r ../Inspect.jar .)
cp "$out"/*.jar .build/mods/
cp "$out"/Anel_das_Mares_v59.jar .
