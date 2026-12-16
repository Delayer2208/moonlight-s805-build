#!/usr/bin/env python3
"""Patch GNU Make 4.2.1's glibc glob compatibility for modern build hosts."""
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
  # Use the glibc glob interface v2 implementation in the bundled glob code.
  sed -i 's/# if _GNU_GLOB_INTERFACE_VERSION == GLOB_INTERFACE_VERSION/# if _GNU_GLOB_INTERFACE_VERSION >= GLOB_INTERFACE_VERSION/' \\
    "$PKG_BUILD/glob/glob.c"
  # GNU Make 4.2.1 must initialise gl_lstat for modern glob implementations.
  # Backport upstream make commit 193f1e81edd6b1b56b0eb0ff8aa4b41c7b4257b4.
  python3 - "$PKG_BUILD/dir.c" <<'PYMAKEPATCH'
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
text = path.read_text()
old = '''#endif

void
dir_setup_glob (glob_t *gl)
'''
new = '''#endif

/* Similarly for lstat.  */
#if !defined(lstat) && !defined(WINDOWS32) || defined(VMS)
# ifndef VMS
#  ifndef HAVE_SYS_STAT_H
int lstat (const char *path, struct stat *sbuf);
#  endif
# else
#   ifdef lstat
#     undef lstat
#   endif
# endif
# define local_lstat lstat
#elif defined(WINDOWS32)
# define local_lstat local_stat
#else
static int
local_lstat (const char *path, struct stat *buf)
{
  int e;
  EINTRLOOP (e, lstat (path, buf));
  return e;
}
#endif

void
dir_setup_glob (glob_t *gl)
'''
if text.count(old) != 1:
    raise SystemExit("unexpected GNU Make dir.c layout before lstat backport")
text = text.replace(old, new)
old = '''  gl->gl_closedir = free;
  gl->gl_stat = local_stat;
'''
new = '''  gl->gl_closedir = free;
  gl->gl_lstat = local_lstat;
  gl->gl_stat = local_stat;
'''
if text.count(old) != 1:
    raise SystemExit("unexpected GNU Make dir.c glob setup")
path.write_text(text.replace(old, new))
PYMAKEPATCH
}"""
if source.count(old) != 1:
    raise SystemExit("unexpected GNU Make package recipe; refusing an unsafe patch")
recipe.write_text(source.replace(old, new))
print("Patched GNU Make 4.2.1 for glibc glob v2 and gl_lstat callback compatibility")
