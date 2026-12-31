#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
. ./classpath.sh
test ! -e runs || { echo "Diretório runs já existe. Preserve os resultados e use outra cópia.";exit 2; }
mkdir -p runs/report
for d in ref EE FF;do cp -R inputs/empty "runs/world$d";done
status=0
run(){ "$@" || { echo "FAIL $*"; status=1; }; }
run "$JAVA" -Xmx4400m -cp ".build/mods/Inspect.jar:$CP" teste.Probe runs/worldref runs/ref 1 -64,-64,63,63
for d in EE FF; do
  step=1
  if [ "$d" = FF ];then step=-1;fi
  run "$JAVA" -Xmx4400m -Dfabric.modsFolder=.build/mods -Danel.audit=true "-Danel.args=runs/world$d runs/$d $step $(python3 areas.py "$step")" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
  run python3 tests/structures.py runs/$d runs/report/structures-$d.json
  run python3 tests/surface.py runs/$d runs/report/water-$d.json
  run python3 tests/ponds.py runs/$d runs/report/ponds-$d.json
  run python3 tests/rivers.py runs/$d runs/report/rivers-$d.json
  run python3 tests/access.py runs/$d runs/report/access-$d.json
  run python3 tests/shafts.py runs/$d runs/report/shafts-$d.json
  run python3 tests/passage.py runs/$d runs/report/passage-$d.json
  run python3 tests/snow.py runs/$d runs/report/snow-$d.json
  run python3 tests/peak.py runs/$d runs/report/peak-$d.json
  run python3 tests/west.py runs/$d runs/report/west-$d.json
  run python3 tests/valley46.py runs/$d runs/report/valley46-$d.json
  run python3 tests/landscape.py runs/$d runs/report/landscape-$d.json
  run python3 tests/cap_support.py runs/$d runs/report/landscape-$d.json runs/report/caps-$d.json
  run python3 tests/edges.py runs/$d runs/report/edges-$d.json
  run python3 tests/locations.py runs/$d runs/report/locations-$d.csv
done
run python3 tests/caves.py measure runs/ref runs/report/vanilla.json
run python3 tests/caves.py measure runs/EE runs/report/custom.json
run python3 tests/caves.py runs/report/{vanilla,custom,caves}.json
run python3 tests/order.py runs/EE runs/FF runs/report
for d in forward reverse; do
  cp -R inputs/empty "runs/world$d"
  step=1
  if [ "$d" = reverse ];then step=-1;fi
  run "$JAVA" -Xmx2100m -cp ".build/mods/Inspect.jar:$CP" teste.Probe "runs/world$d" "runs/$d" "$step" -8,-8,7,7
done
run python3 tests/native_order.py runs/forward runs/reverse runs/report/native-order.json
run python3 tests/facets.py runs/EE runs/report/facets-EE.json
run python3 tests/other.py init runs/wCTRL1 runs/wCTRL2 runs/wCTRL3
args=(-XX:ActiveProcessorCount=2 -Xmx1220m -Danel.expectedSeed=26427023)
run "$JAVA" "${args[@]}" -cp ".build/mods/Inspect.jar:$CP" teste.Probe runs/wCTRL1 runs/CTRL1 1 -4,-4,3,3
run "$JAVA" "${args[@]}" -Dfabric.modsFolder=.build/mods -Danel.audit=true "-Danel.args=runs/wCTRL2 runs/CTRL2 1 -4,-4,3,3" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
run python3 tests/other.py runs/CTRL1 runs/CTRL2 runs/report/other.json
mkdir -p runs/bare
cp .build/mods/Inspect.jar runs/bare/
run "$JAVA" "${args[@]}" -Dfabric.modsFolder=runs/bare -Danel.audit=true "-Danel.args=runs/wCTRL3 runs/CTRL3 1 -4,-4,3,3" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
run python3 tests/other.py runs/CTRL3 runs/CTRL2 runs/report/other-fabric.json
run python3 tests/other.py runs/CTRL1 runs/CTRL3 runs/report/other-controls.json
run python3 tests/other.py init runs/wTERR1 runs/wTERR2
run "$JAVA" "${args[@]}" -Danel.terrainOnly=true -cp ".build/mods/Inspect.jar:$CP" teste.Probe runs/wTERR1 runs/TERR1 1 -4,-4,3,3
run "$JAVA" "${args[@]}" -Danel.terrainOnly=true -Dfabric.modsFolder=.build/mods -Danel.audit=true "-Danel.args=runs/wTERR2 runs/TERR2 1 -4,-4,3,3" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
run python3 tests/other.py runs/TERR1 runs/TERR2 runs/report/terrain-other.json
gzip -c runs/EE/states.txt >runs/report/states.txt.gz
cp runs/EE/biomes.txt runs/report/
exit "$status"
