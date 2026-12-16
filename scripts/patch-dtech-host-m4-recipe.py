#!/usr/bin/env python3
"""Add the modern-glibc source patch to dtech's host M4 recipe."""
import pathlib
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-m4-recipe.py <packages/devel/m4/package.mk>")

recipe = pathlib.Path(sys.argv[1])
source = recipe.read_text()
old = """PKG_CONFIGURE_OPTS_HOST="gl_cv_func_gettimeofday_clobber=no --target=$TARGET_NAME"

post_makeinstall_host() {"""
new = """PKG_CONFIGURE_OPTS_HOST="gl_cv_func_gettimeofday_clobber=no --target=$TARGET_NAME"

pre_configure_host() {
  python3 "$MOONLIGHT_M4_PATCHER" "$PKG_BUILD/lib/c-stack.c"
}

post_makeinstall_host() {"""
if source.count(old) != 1:
    raise SystemExit("unexpected GNU M4 package recipe; refusing an unsafe patch")
recipe.write_text(source.replace(old, new))
print("Enabled GNU M4 host compatibility patch")
