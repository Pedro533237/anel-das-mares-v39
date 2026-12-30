#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
. ./classpath.sh
test ! -e runs || { echo "Diretório runs já existe. Preserve os resultados e use outra cópia.";exit 2; }
mkdir -p runs/report
for d in ref E F;do cp -R inputs/empty "runs/world$d";done
status=0
run(){ "$@" || { echo "FAIL $*"; status=1; }; }
run "$JAVA" -Xmx4400m -cp ".build/mods/Inspect.jar:$CP" teste.Probe runs/worldref runs/ref 1 -64,-64,63,63
for d in E F; do
  step=1
  if [ "$d" = F ];then step=-1;fi
  run "$JAVA" -Xmx4400m -Dfabric.modsFolder=.build/mods -Danel.audit=true "-Danel.args=runs/world$d runs/$d $step $(python3 areas.py "$step")" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
  run python3 tests/structures.py runs/$d runs/report/structures-$d.json
  run python3 tests/surface.py runs/$d runs/report/water-$d.json
  run python3 tests/ponds.py runs/$d runs/report/ponds-$d.json
  run python3 tests/rivers.py runs/$d runs/report/rivers-$d.json
  run python3 tests/locations.py runs/$d runs/report/locations-$d.csv
done
run python3 tests/caves.py measure runs/ref runs/report/vanilla.json
run python3 tests/caves.py measure runs/E runs/report/custom.json
run python3 tests/caves.py runs/report/{vanilla,custom,caves}.json
run python3 tests/order.py runs/E runs/F runs/report
for d in forward reverse; do
  cp -R inputs/empty "runs/world$d"
  step=1
  if [ "$d" = reverse ];then step=-1;fi
  run "$JAVA" -Xmx2100m -cp ".build/mods/Inspect.jar:$CP" teste.Probe "runs/world$d" "runs/$d" "$step" -8,-8,7,7
done
run python3 tests/native_order.py runs/forward runs/reverse runs/report/native-order.json
exit "$status"
