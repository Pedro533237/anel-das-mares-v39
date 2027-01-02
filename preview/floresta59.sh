#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=4
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
g++ -O3 -ffast-math -fopenmp -std=c++17 preview/ray.cpp -o "$temp/ray"
python3 preview/volume.py "$1" 144 -464 0 "$temp/area" 847 95
"$temp/ray" "$temp/area" 496 295 -184 496 64 -184 1760 2 -704 -.56 .36 1450 | convert ppm:- -crop 1760x1400+0+180 +repage -quality 95 "$2"
