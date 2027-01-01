#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
. ./classpath.sh
test ! -e amostra || { echo "A pasta amostra já existe. Use outra cópia."; exit 2; }
mkdir amostra
cp -R inputs/empty amostra/mundo
areas="-24,-38,-11,-26 20,-30,27,-21 -44,-22,-35,-12 -35,13,-28,22 23,28,29,37 12,34,18,40 -18,-23,-15,-22 12,-16,32,-9 -24,-17,-13,-12 -40,-36,-37,-30 -4,-4,3,3 -37,-32,-32,-29 -13,-44,-10,-40 11,26,13,28 -82,-29,-82,-28 -66,0,-65,1 -90,27,-88,28 0,-65,1,-64 16,80,18,81 -109,-63,-109,-62 -98,88,-98,89 -56,-98,-56,-97 86,100,87,101 127,-78,127,-77 120,36,120,37"
"$JAVA" -Xmx3200m -Dfabric.modsFolder=.build/mods -Danel.export=true -Danel.audit=true "-Danel.args=amostra/mundo amostra/dados 1 $areas" -cp "$CP:$FP" net.fabricmc.loader.impl.launch.knot.KnotServer
python3 tests/amostra54.py amostra/dados
python3 tests/ships55.py amostra/dados
