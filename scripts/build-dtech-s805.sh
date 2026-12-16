#!/usr/bin/env bash
# Run from a prepared dtech LibreELEC-AML 9.2.8.11 source tree.
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Usage: $0 <LibreELEC-AML source tree> <Moonlight source checkout> [output.zip]" >&2
  exit 2
fi

LE_ROOT="$(cd "$1" && pwd)"
MOONLIGHT_SOURCE="$(cd "$2" && pwd)"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUTPUT="${3:-$REPO_ROOT/dist/script.moonlight.s805-0.1.0.zip}"

if [[ "$(id -u)" -eq 0 ]]; then
  echo "Run as an ordinary user; the LibreELEC build system refuses root builds." >&2
  exit 1
fi
[[ -x "$LE_ROOT/scripts/build" ]] || { echo "Not a LibreELEC build tree: $LE_ROOT" >&2; exit 1; }
[[ -d "$MOONLIGHT_SOURCE/third_party/moonlight-common-c" ]] || { echo "Moonlight Common C submodule is missing; clone recursively." >&2; exit 1; }
[[ -s "$MOONLIGHT_SOURCE/third_party/SDL_GameControllerDB/gamecontrollerdb.txt" ]] || { echo "Controller database submodule is missing." >&2; exit 1; }

PKG_DIR="$LE_ROOT/packages/misc/moonlight-s805"
mkdir -p "$PKG_DIR"
cp "$REPO_ROOT/dtech-package/moonlight-s805/package.mk" "$PKG_DIR/package.mk"

# LibreELEC 9.2.8.11 has older host Make and M4 releases. Patch their
# compatibility issues with modern glibc before starting the build.
python3 "$REPO_ROOT/scripts/patch-dtech-host-make.py" \
  "$LE_ROOT/packages/devel/make/package.mk"
python3 "$REPO_ROOT/scripts/patch-dtech-host-m4-recipe.py" \
  "$LE_ROOT/packages/devel/m4/package.mk"

# Binutils 2.32's optional gold linker fails with current host GCC because
# gold/errors.h relies on an indirect <string> include. We do not use gold;
# LibreELEC uses the default BFD linker, so disable this optional component.
python3 - "$LE_ROOT/packages/devel/binutils/package.mk" <<'PY'
import pathlib
import sys
p = pathlib.Path(sys.argv[1])
s = p.read_text()
if '--enable-gold' in s:
    s = s.replace('--enable-gold', '--disable-gold', 1)
elif '--disable-gold' not in s:
    raise SystemExit("unexpected binutils host recipe: gold option not found")
p.write_text(s)
print("Disabled unused Binutils gold linker for host build")
PY

export MOONLIGHT_M4_PATCHER="$REPO_ROOT/scripts/patch-dtech-host-m4.py"
export MOONLIGHT_SOURCE
export MOONLIGHT_PATCHER="$REPO_ROOT/scripts/apply-s805-patches.py"
export MOONLIGHT_PACKAGER="$REPO_ROOT/scripts/package-kodi-addon.py"
export MOONLIGHT_ADDON_SOURCE="$REPO_ROOT/kodi-addon"
export MOONLIGHT_OUTPUT="$(mkdir -p "$(dirname "$OUTPUT")" && cd "$(dirname "$OUTPUT")" && pwd)/$(basename "$OUTPUT")"

cd "$LE_ROOT"
PROJECT=S805 DEVICE=HD18Q ARCH=arm \
  scripts/build moonlight-s805:target

[[ -s "$MOONLIGHT_OUTPUT" ]] || { echo "Build finished without producing the Kodi ZIP." >&2; exit 1; }
echo "Created: $MOONLIGHT_OUTPUT"
