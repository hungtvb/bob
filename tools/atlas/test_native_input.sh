#!/bin/sh
# Run with a freshly built Bob executable as argument.
set -eu
bob=${1:?path to patched bob}
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
printf 'v 0 0 0\nv 1 0 0\nv 0 1 0\nv 0 0 1\nf 1 3 2\nf 1 2 4\nf 2 3 4\nf 3 1 4\n' > "$d/t.obj"
echo 'piece = _input | smooth(35) | mat(color=(1,.5,.1))' > "$d/t.pipe"
"$bob" eval --mesh "$d/t.obj" --out "$d/t.stl" "$d/t.pipe"
"$bob" render --mesh "$d/t.stl" --preview --out "$d/t.png" "$d/t.pipe"
test -s "$d/t.png"
if "$bob" eval --mesh "$d/t.obj" --mesh "$d/t.obj" "$d/t.pipe"; then exit 1; fi
if "$bob" eval "$d/t.pipe"; then exit 1; fi
