#!/bin/sh
# Usage: sh bench/atlas/export_blink.sh /path/to/bob Head.obj Blink.glb
set -eu
if [ "$#" -ne 3 ]; then
    echo "usage: $0 BOB HEAD.obj OUT.glb" >&2
    exit 2
fi
exec "$1" eval --mesh "$2" --animate Blink --frames 157 --fps 60 \
    --keys 0,36=0,38,39,40,42,44=42,46=40,48=39,51=38,55=0,109=0,111=38,112=39,113=40,114=42,116=42,118=40,120=39,123=38,127=0,156=0 \
    --out "$3" "$(dirname "$0")/blink.pipe"
