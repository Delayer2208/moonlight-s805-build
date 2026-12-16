#!/usr/bin/env python3
"""Make GNU M4 1.4.18's SIGSTKSZ constant on modern glibc hosts."""
import pathlib
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-m4.py <lib/c-stack.c>")

path = pathlib.Path(sys.argv[1])
source = path.read_text()

# M4 1.4.18's gnulib source spells the include as "# include <signal.h>"
# and then tests SIGSTKSZ in a preprocessor expression. On glibc 2.34+
# SIGSTKSZ can expand to sysconf(...), which is not valid in #if or an
# array bound. Replace the complete legacy conditional with a fixed,
# conservative alternate-stack size.
pattern = re.compile(
    r"(?m)^[ \t]*#[ \t]*ifndef[ \t]+SIGSTKSZ[ \t]*\n.*?^[ \t]*#[ \t]*endif[ \t]*$",
    re.DOTALL,
)
replacement = """/* glibc 2.34+ may define SIGSTKSZ using sysconf, which is not
   a compile-time constant. GNU M4 1.4.18's gnulib code needs a constant
   array bound, so use the conservative 64 KiB alternate stack. */
#ifdef SIGSTKSZ
# undef SIGSTKSZ
#endif
#define SIGSTKSZ 65536
"""
patched, count = pattern.subn(replacement.rstrip(), source, count=1)
if count != 1:
    raise SystemExit("unexpected GNU M4 c-stack.c SIGSTKSZ block")
path.write_text(patched)
print("Patched GNU M4 1.4.18 SIGSTKSZ for modern glibc")
