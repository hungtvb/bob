#!/usr/bin/env bash
# Run from a Bob checkout. The compiler checkout must be a trusted, dedicated workspace.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
rattle=$root/third_party/rattle
pin=3237c1496bb7566637d2bacf51c67d8c984d4e56
toolchain=nightly-2026-08-15
bazel=${BAZEL:-bazel}
case ${1:-build} in
  bootstrap)
    if [[ ! -e "$rattle" && ! -L "$rattle" ]]; then
      mkdir -p third_party
      git clone --no-checkout https://github.com/anthropics/rattle.git "$rattle"
      git -C "$rattle" checkout --detach "$pin"
    fi
    [[ $(git -C "$rattle" rev-parse HEAD) == "$pin" ]] || { echo "Expected Rattle $pin" >&2; exit 1; }
    if [[ ! -x "$rattle/rattle/build/rattle" ]]; then
      if compgen -G "$rattle/rattle/build/stage[1-5]" >/dev/null; then
        echo 'Existing bootstrap stages detected. Check the running build before restarting.' >&2
        exit 1
      fi
      if [[ -r /proc/meminfo ]] && awk '/^(MemTotal|SwapTotal):/{s+=$2} END{exit !(s<16601563)}' /proc/meminfo; then
        echo "Rattle std resolution needs about 17 GB. Use a larger host or a trusted prebuilt compiler." >&2
        exit 1
      fi
      if [[ -n ${SSL_CERT_FILE:-} ]]; then export CARGO_HTTP_CAINFO=${CARGO_HTTP_CAINFO:-$SSL_CERT_FILE}; fi
      rustup toolchain install "$toolchain" --profile minimal --component rustfmt,clippy --target x86_64-unknown-linux-musl
      (cd "$rattle/rattle"; RUSTUP_TOOLCHAIN="$toolchain" ./bootstrap.sh)
    fi
    ;;
  build|resolve) ;;
  *) echo 'Usage: build_native.sh [bootstrap|build|resolve]' >&2; exit 2 ;;
esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
flags=(--batch)
if [[ -n ${SSL_CERT_FILE:-} ]]; then
  # Add only the trusted CA bundle supplied by the environment to a private JVM store.
  store=${JAVA_CACERTS:-/etc/ssl/certs/java/cacerts}
  cp "$store" "$tmp/trust"
  chmod u+w "$tmp/trust"
  awk -v dir="$tmp" '/BEGIN CERTIFICATE/{n++;active=1}
    active{print > (dir "/ca" n ".pem")}
    /END CERTIFICATE/{active=0}' "$SSL_CERT_FILE"
  for cert in "$tmp"/ca*.pem; do
    keytool -importcert -noprompt -alias "atlas-${cert##*/}" -file "$cert" \
      -keystore "$tmp/trust" -storepass changeit
  done
  flags+=("--host_jvm_args=-Djavax.net.ssl.trustStore=$tmp/trust"
          --host_jvm_args=-Djavax.net.ssl.trustStorePassword=changeit)
fi
if [[ ${1:-build} == resolve ]]; then
  "$bazel" "${flags[@]}" build --nobuild //:bob
  exit
fi
[[ -x "$rattle/rattle/build/rattle" ]] || { echo 'No bootstrapped compiler yet' >&2; exit 1; }
"$bazel" "${flags[@]}" build --jobs="${BOB_JOBS:-3}" //:bob
sh tools/atlas/test_native_input.sh "$root/bazel-bin/bob"
if [[ -n ${PORTRAIT_DIR:-} ]]; then
  "$root/bazel-bin/bob" eval --mesh "$PORTRAIT_DIR/Portrait.obj" \
    --render "$PORTRAIT_DIR/direct.png" "$PORTRAIT_DIR/native.pipe"
fi
