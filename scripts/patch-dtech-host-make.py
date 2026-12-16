#!/usr/bin/env python3
"""Patch GNU Make 4.2.1's stale glibc glob-interface check for modern hosts."""
import pathlib
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-make.py <packages/devel/make/package.mk>")

recipe = pathlib.Path(sys.argv[1])
source = recipe.read_text()
old = """pre_configure_host() {
  export CC=$LOCAL_CC
}"""
new = """pre_configure_host() {
  export CC=$LOCAL_CC
  # glibc 2 exposes glob interface version 2; GNU Make 4.2.1 only
  # recognizes version 1 and otherwise links obsolete __stat internals.
  sed -i 's/# if _GNU_GLOB_INTERFACE_VERSION == GLOB_INTERFACE_VERSION/# if _GNU_GLOB_INTERFACE_VERSION >= GLOB_INTERFACE_VERSION/' \\
    "$PKG_BUILD/glob/glob.c"
}"""
if source.count(old) != 1:
    raise SystemExit("unexpected GNU Make package recipe; refusing an unsafe patch")
recipe.write_text(source.replace(old, new))
print("Patched GNU Make 4.2.1 host recipe for glibc glob interface v2")
