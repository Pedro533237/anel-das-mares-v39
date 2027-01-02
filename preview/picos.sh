#!/usr/bin/env bash
set -eu
export OMP_NUM_THREADS=4
out=$2
mkdir -p "$out"
g++ -O3 -ffast-math -fopenmp -std=c++17 preview/ray.cpp -o "$out/ray"
python3 preview/volume.py "$1" -592 -304 0 "$out/west" -289 -81
python3 preview/volume.py "$1" 256 80 0 "$out/east" 799 431
"$out/ray" "$out/east" 467 188 420 481 121 262 1440 2 93 -.45 .68 460 | convert ppm:- "$out/selva.png"
"$out/ray" "$out/west" -410 193 -83 -432 97 -188 1440 2 91 .45 .56 370 | convert ppm:- "$out/taiga.png"
python3 preview/volume.py "$1" 464 432 0 "$out/mesa" 719 639
"$out/ray" "$out/mesa" 651 190 614 551 81 547 1440 2 67 .62 .24 410 | convert ppm:- -crop 1152x648+210+135 +repage "$out/litoral.png"
