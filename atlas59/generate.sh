#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
. ./classpath.sh
mod=${1:-dist/Anel_das_Mares_v59.jar}
mkdir -p .build/atlas dist
"$JAVA" -jar .deps/ecj.jar -25 -proc:none -cp "$CP$SEP$FP$SEP$mod" -d .build/atlas atlas59/Surface.java atlas56/SeaChart.java
for pair in Surface:surface SeaChart:sea; do
 "$JAVA" -cp ".build/atlas$SEP$CP$SEP$FP$SEP$mod" "anel.${pair%:*}" "atlas59/${pair#*:}.raw"
done
python3 atlas59/base.py
python3 atlas59/poster.py
python3 atlas59/html.py
