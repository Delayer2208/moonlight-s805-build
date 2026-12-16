#!/usr/bin/env python3
"""Make GNU M4's alternate signal-stack size constant on modern glibc hosts."""
import pathlib
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-m4.py <lib/c-stack.c>")

path = pathlib.Path(sys.argv[1])
lines = path.read_text().splitlines(keepends=True)

replacement = [
    "/* glibc 2.34+ may expose SIGSTKSZ through sysconf, so it is not a\n",
    "   compile-time constant. Use a fixed 64 KiB alternate stack. */\n",
    "#ifdef SIGSTKSZ\n",
    "# undef SIGSTKSZ\n",
    "#endif\n",
    "#define SIGSTKSZ 65536\n",
]

# Preferred path: replace the original gnulib fallback block. Match the
# directive independently of whitespace and balance nested preprocessor
# conditionals rather than stopping at the first #endif.
start = next(
    (i for i, line in enumerate(lines)
     if re.match(r"^[ \t]*#[ \t]*ifndef[ \t]+SIGSTKSZ\\b", line)),
    None,
)

if start is not None:
    depth = 0
    end = None
    for i in range(start, len(lines)):
        if re.match(r"^[ \t]*#[ \t]*(if|ifdef|ifndef)\\b", lines[i]):
            depth += 1
        elif re.match(r"^[ \t]*#[ \t]*endif\\b", lines[i]):
            depth -= 1
            if depth == 0:
                end = i
                break
    if end is None:
        raise SystemExit("GNU M4 c-stack.c: SIGSTKSZ conditional has no matching #endif")
    lines[start:end + 1] = replacement
else:
    # Some LibreELEC/gnulib source snapshots express the guard differently.
    # In that case, force the constant immediately before the first use,
    # after c-stack.c's headers have been included.
    first_use = next(
        (i for i, line in enumerate(lines)
         if "SIGSTKSZ" in line and not line.lstrip().startswith(("/*", "*", "//"))),
        None,
    )
    if first_use is None:
        excerpt = "".join(lines[:80])
        raise SystemExit(
            "GNU M4 c-stack.c: no SIGSTKSZ reference found; source does not "
            "match the expected gnulib file. First 80 lines:\\n" + excerpt
        )
    lines[first_use:first_use] = replacement

result = "".join(lines)
path.write_text(result)
if not re.search(r"^#define SIGSTKSZ 65536$", result, re.M):
    raise SystemExit("GNU M4 c-stack.c: failed to install constant SIGSTKSZ")
print("Patched GNU M4 c-stack.c: SIGSTKSZ is fixed at 65536")
