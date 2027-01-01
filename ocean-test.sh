#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
. ./classpath.sh
mkdir sea-run
read -r -a areas < sea-areas.txt
for id in ref mod;do cp -R inputs/empty "sea-run/world-$id";done
"$JAVA" -Xmx3200m -cp ".build/mods/Inspect.jar:$CP" teste.Probe sea-run/world-ref sea-run/ref 1 "${areas[@]}"
"$JAVA" -Xmx3200m -Dfabric.modsFolder=.build/mods -Danel.export=true -Danel.audit=true "-Danel.args=sea-run/world-mod sea-run/mod 1 ${areas[*]}" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
python3 tests/edges.py sea-run/mod sea-run/edges.json
python3 tests/sea55.py sea-run/mod sea-run/ref sea-run/check.json "$@"
