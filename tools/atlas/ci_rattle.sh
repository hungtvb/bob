#!/usr/bin/env bash
# Each invocation runs in a fresh Ubuntu Actions VM with the previous artifact.
set -euo pipefail
pin=$(sed -n 's/^pin=//p' tools/atlas/build_native.sh)
nightly=$(sed -n 's/^toolchain=//p' tools/atlas/build_native.sh)
[[ $pin =~ ^[0-9a-f]{40}$ && $nightly == nightly-* ]]
grep -qw avx2 /proc/cpuinfo
free -h
df -h .
if (( $(awk '/^SwapTotal:/ {print $2}' /proc/meminfo) < 8000000 )); then
  sudo fallocate -l 8G /atlas.swap
  sudo chmod 600 /atlas.swap
  sudo mkswap /atlas.swap
  sudo swapon /atlas.swap
fi
git init -q third_party/rattle
git -C third_party/rattle fetch --depth=1 https://github.com/anthropics/rattle.git "$pin"
git -C third_party/rattle checkout --detach "$pin"
if [[ $1 == bob ]]; then
  install -D rattle-bin third_party/rattle/rattle/build/rattle
  bash tools/atlas/build_native.sh build
  cp -L bazel-bin/bob bob-linux-x86_64
  sha256sum bob-linux-x86_64 > SHA256SUMS
  exit
fi
export RUSTUP_TOOLCHAIN=$nightly CARGO_BUILD_JOBS=2 JOBS=3
rustup toolchain install "$nightly" --profile minimal --component rustfmt,clippy --target x86_64-unknown-linux-musl
out=$PWD
cd third_party/rattle/rattle
source bootstrap/steps.sh
export ANTT_CACHE_DIR=$PWD/build/stage1/antt-cache
mkdir -p build/stage{1..5}
if [[ $1 == antt ]]; then
  build_antt
  cp build/cargo/release/antt "$out/antt-bin"
  exit
fi
install -D "$out/antt-bin" build/cargo/release/antt
generate_sources
bootstrap/mounts/generate.sh
case $1 in
  stage1)
    compile_with_antt build/stage1/bootstrap
    cp build/stage1/bootstrap "$out/bootstrap-bin"
    ;;
  compiler)
    install "$out/bootstrap-bin" build/stage1/bootstrap
    # build_image runs Cargo offline in upstream's bootstrap.
    (cd ../antt && cargo fetch --locked --target "$musl")
    grep -qx 'echo "Stage 2"' bootstrap.sh
    sed -n '/^echo "Stage 2"$/,$p' bootstrap.sh > build/finish.sh
    source build/finish.sh
    cp build/rattle "$out/rattle-bin"
    ;;
  *) exit 2 ;;
esac
