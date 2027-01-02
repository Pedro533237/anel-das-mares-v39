#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
. ./classpath.sh
mkdir belt-run
areas="-128,-128,-1,-65 0,-128,127,-65 -128,-64,-65,63 64,-64,127,63 -128,64,-1,127 0,64,127,127"
for id in ref mod;do cp -R inputs/empty "belt-run/world-$id";done
opts=(-Xmx3400m -Danel.terrainOnly=true -Danel.seaCounts=true)
"$JAVA" "${opts[@]}" -cp ".build/mods/Inspect.jar:$CP" teste.Probe belt-run/world-ref belt-run/ref 1 $areas
"$JAVA" "${opts[@]}" -Dfabric.modsFolder=.build/mods -Danel.audit=true "-Danel.args=belt-run/world-mod belt-run/mod 1 $areas" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
python3 tests/belt56.py belt-run/profile.json belt-run/mod belt-run/ref
