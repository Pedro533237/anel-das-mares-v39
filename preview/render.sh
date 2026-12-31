#!/usr/bin/env bash
# Run from the project root after the server tests, e.g. bash preview/render.sh runs/EE gallery
set -euo pipefail
in=$1
out=$2
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export OMP_NUM_THREADS=4
g++ -O3 -march=native -ffast-math -fopenmp -std=c++17 preview/ray.cpp -o "$tmp/ray"
scene(){ local file=$1 name=$2;shift 2;"$tmp/ray" "$tmp/$file" "$@" | convert ppm:- -quality 96 "$out/$name.jpg"; }
python3 preview/volume.py "$in" -290 -577 300 "$tmp/north"
scene north Taiga_v49 -291 319 -565 -291 69 -575 1350 2 -579 -.32 .58 1333
