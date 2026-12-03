#!/usr/bin/env bash
# Reproduce or build the upstream BIND 9 fixes for CVE-2026-19630 / 19667.
#
#   ./build-patched.sh --verify 9.20 19630
#   ./build-patched.sh --build  9.21 19667
#
# The patch is applied to the exact parent commit of the upstream fix, then
# every changed file is compared against the fix commit's blob. This is a
# provenance check, not a supported production backport. Use the fixed
# releases (9.20.30+ / 9.21.27+) in production.
set -euo pipefail

MODE="${1:-}"
BRANCH="${2:-}"
CVE="${3:-}"

usage() {
    echo "usage: $0 --verify|--build <9.20|9.21> <19630|19667>" >&2
    exit 2
}

[[ "$MODE" == "--verify" || "$MODE" == "--build" ]] || usage
[[ "$BRANCH" == "9.20" || "$BRANCH" == "9.21" ]] || usage
[[ "$CVE" == "19630" || "$CVE" == "19667" ]] || usage

case "$BRANCH-$CVE" in
    9.20-19630) PARENT=1e1d0d42b596de096336244a76127829d4f1ea36
                FIX=5e8a2e1c76a2541d74910a44d548a545b5b7ad9c
                PATCH=bind9-9.20-CVE-2026-19630.patch ;;
    9.21-19630) PARENT=13fe8e97f81ae6e2ec21d5c8e3c56c880c472eac
                FIX=6b80ca9b191aa6c0f54b4733c4cdd90e9f978d7a
                PATCH=bind9-9.21-CVE-2026-19630.patch ;;
    9.20-19667) PARENT=c966177f6c8162cbe0e24a8eff2c237c69b674bb
                FIX=dbf08c8581b79d3abf3bca5f6f6b15d1e31ef8a9
                PATCH=bind9-9.20-CVE-2026-19667.patch ;;
    9.21-19667) PARENT=7fd25ab3b55b1f514a363ffce2735b42b7b361c9
                FIX=a812d252eaf5e7a6d228a68a758b9fe5d12551db
                PATCH=bind9-9.21-CVE-2026-19667.patch ;;
esac

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$HERE/work-$BRANCH-$CVE"
PATCHFILE="$HERE/$PATCH"

[[ -f "$PATCHFILE" ]] || { echo "missing patch: $PATCHFILE" >&2; exit 1; }

if [[ ! -d "$WORK/.git" ]]; then
    echo "==> cloning isc-projects/bind9 (partial clone) into $WORK"
    git clone --filter=blob:none --no-checkout \
        https://gitlab.isc.org/isc-projects/bind9.git "$WORK"
fi

cd "$WORK"
echo "==> fetching tags"
git fetch --tags --force origin >/dev/null 2>&1 || true
echo "==> checking out pre-fix parent $PARENT"
git checkout --detach --force "$PARENT" >/dev/null
git reset --hard --quiet "$PARENT"
git clean -fdq

echo "==> applying $PATCH"
git apply --check "$PATCHFILE"
git apply "$PATCHFILE"

echo "==> comparing every changed file against fix commit $FIX"
mapfile -t FILES < <(grep '^+++ b/' "$PATCHFILE" | sed 's|^+++ b/||')
ok=0
bad=0
for f in "${FILES[@]}"; do
    if [[ "$(git hash-object "$f")" == "$(git rev-parse "$FIX:$f")" ]]; then
        ok=$((ok + 1))
    else
        echo "MISMATCH: $f" >&2
        bad=$((bad + 1))
    fi
done

echo "==> $ok/${#FILES[@]} files byte-identical to the fix commit"
if [[ "$bad" -ne 0 ]]; then
    echo "FAIL" >&2
    exit 1
fi
echo "PASS"

if [[ "$MODE" == "--build" ]]; then
    echo "==> building (autotools)"
    if ! command -v autoreconf >/dev/null 2>&1; then
        echo "autoreconf not found: install autoconf, automake, libtool" >&2
        exit 1
    fi
    autoreconf -fi
    ./configure --prefix="$WORK/install" --disable-doh
    make -j"$(nproc)"
    echo "==> built: $WORK/bin/named/named"
fi