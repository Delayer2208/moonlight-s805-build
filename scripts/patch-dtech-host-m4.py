#!/usr/bin/env python3
"""Make GNU M4 1.4.18's SIGSTKSZ constant on modern glibc hosts."""
import pathlib
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-m4.py <lib/c-stack.c>")

path = pathlib.Path(sys.argv[1])
lines = path.read_text().splitlines(keepends=True)

# Find the SIGSTKSZ conditional by its directive, then its matching #endif.
# GNU M4's bundled gnulib has appeared with different whitespace and comments
# across source snapshots, so do not depend on an exact multiline block.
start = next(
    (i for i, line in enumerate(lines)
     if re.match(r"^[ \\t]*#[ \\t]*ifndef[ \\t]+SIGSTKSZ\\b", line)),
    None,
)
if start is None:
    raise SystemExit("GNU M4 c-stack.c: could not find #ifndef SIGSTKSZ")
end = next(
    (i for i in range(start + 1, len(lines))
     if re.match(r"^[ \\t]*#[ \\t]*endif\\b", lines[i])),
    None,
)
if end is None:
    raise SystemExit("GNU M4 c-stack.c: SIGSTKSZ conditional has no #endif")

replacement = [
    "/* glibc 2.34+ may define SIGSTKSZ using sysconf, which is not a\n",
    "   compile-time constant. Use a fixed 64 KiB alternate stack. */\n",
    "#ifdef SIGSTKSZ\n",
    "# undef SIGSTKSZ\n",
    "#endif\n",
    "#define SIGSTKSZ 65536\n",
]
lines[start:end + 1] = replacement
path.write_text("".join(lines))
print("Patched GNU M4 1.4.18 SIGSTKSZ for modern glibc")
