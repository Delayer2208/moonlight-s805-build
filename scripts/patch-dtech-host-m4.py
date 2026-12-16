#!/usr/bin/env python3
"""Make GNU M4 1.4.18's SIGSTKSZ constant on modern glibc hosts."""
import pathlib
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-m4.py <lib/c-stack.c>")

path = pathlib.Path(sys.argv[1])
source = path.read_text()
needle = "#include <signal.h>"
replacement = """#include <signal.h>

/* glibc 2.34+ exposes SIGSTKSZ through sysconf, so it is not a
   compile-time constant. GNU M4 1.4.18's gnulib code needs an array
   bound and a preprocessor comparison; use the conservative 64 KiB
   alternate stack used by newer gnulib releases. */
#ifdef SIGSTKSZ
# undef SIGSTKSZ
#endif
#define SIGSTKSZ 65536"""
if source.count(needle) != 1:
    raise SystemExit("unexpected GNU M4 c-stack.c signal.h include")
path.write_text(source.replace(needle, replacement))
print("Patched GNU M4 1.4.18 SIGSTKSZ for modern glibc")
