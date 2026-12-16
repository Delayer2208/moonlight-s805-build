#!/usr/bin/env python3
"""Backport the gnulib SIGSTKSZ fix to GNU M4 1.4.18 on glibc 2.34+."""
import pathlib
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-dtech-host-m4.py <packages/devel/m4/package.mk>")

recipe = pathlib.Path(sys.argv[1])
source = recipe.read_text()
old = """PKG_CONFIGURE_OPTS_HOST="gl_cv_func_gettimeofday_clobber=no --target=$TARGET_NAME"

post_makeinstall_host() {"""
new = """PKG_CONFIGURE_OPTS_HOST="gl_cv_func_gettimeofday_clobber=no --target=$TARGET_NAME"

pre_configure_host() {
  # GNU M4 1.4.18 assumes SIGSTKSZ is a compile-time constant. glibc 2.34+
  # makes it a run-time expression; backport gnulib's fixed 64 KiB stack.
  python3 - "$PKG_BUILD/lib/c-stack.c" "$PKG_BUILD/lib/c-stack.h" <<'PYM4PATCH'
import pathlib
import sys

c_path, h_path = map(pathlib.Path, sys.argv[1:])
c = c_path.read_text()
old = """#ifndef SIGSTKSZ
# define SIGSTKSZ 16384
#elif HAVE_LIBSIGSEGV && SIGSTKSZ < 16384
/* libsigsegv 2.6 through 2.8 have a bug where some architectures use
   more than the Linux default of an 8k alternate stack when deciding
   if a fault was caused by stack overflow.  */
# undef SIGSTKSZ
# define SIGSTKSZ 16384
#endif"""
new = """/* Storage for the alternate signal stack.
   64 KiB is not too large for Gnulib-using apps, and is large enough
   for all known platforms.  Smaller sizes may run into trouble.
   For example, libsigsegv 2.6 through 2.8 have a bug where some
   architectures use more than the Linux default of an 8 KiB alternate
   stack when deciding if a fault was caused by stack overflow.  */
static max_align_t alternate_signal_stack[(64 * 1024
                                           + sizeof (max_align_t) - 1)
                                          / sizeof (max_align_t)];"""
if c.count(old) != 1:
    raise SystemExit("unexpected GNU M4 c-stack.c SIGSTKSZ definition")
c = c.replace(old, new)
old = """/* Storage for the alternate signal stack.  */
static union
{
  char buffer[SIGSTKSZ];

  /* These other members are for proper alignment.  There's no
     standard way to guarantee stack alignment, but this seems enough
     in practice.  */
  long double ld;
  long l;
  void *p;
} alternate_signal_stack;

"""
if c.count(old) != 1:
    raise SystemExit("unexpected GNU M4 alternate signal stack storage")
c = c.replace(old, "")
old = """                                     alternate_signal_stack.buffer,
                                     sizeof alternate_signal_stack.buffer))"""
new = """                                     alternate_signal_stack,
                                     sizeof alternate_signal_stack))"""
if c.count(old) != 1:
    raise SystemExit("unexpected GNU M4 signal stack handler call")
c = c.replace(old, new)
old = """  st.ss_flags = 0;
# if SIGALTSTACK_SS_REVERSED
  /* Irix mistakenly treats ss_sp as the upper bound, rather than
     lower bound, of the alternate stack.  */
  st.ss_sp = alternate_signal_stack.buffer + SIGSTKSZ - sizeof (void *);
  st.ss_size = sizeof alternate_signal_stack.buffer - sizeof (void *);
# else
  st.ss_sp = alternate_signal_stack.buffer;
  st.ss_size = sizeof alternate_signal_stack.buffer;
# endif"""
new = """  st.ss_flags = 0;
  st.ss_sp = alternate_signal_stack;
  st.ss_size = sizeof alternate_signal_stack;
# if SIGALTSTACK_SS_REVERSED
  /* Irix mistakenly treats ss_sp as the upper bound, rather than
     lower bound, of the alternate stack.  */
  st.ss_size -= sizeof (void *);
  char *ss_sp = st.ss_sp;
  st.ss_sp = ss_sp + st.ss_size;
# endif"""
if c.count(old) != 1:
    raise SystemExit("unexpected GNU M4 sigaltstack setup")
c_path.write_text(c.replace(old, new))

h = h_path.read_text()
old = "must not require more than SIGSTKSZ bytes of stack space."
new = "must not require more than 64 KiB bytes of stack space."
if h.count(old) != 1:
    raise SystemExit("unexpected GNU M4 c-stack.h SIGSTKSZ comment")
h_path.write_text(h.replace(old, new))
PYM4PATCH
}

post_makeinstall_host() {"""
if source.count(old) != 1:
    raise SystemExit("unexpected GNU M4 package recipe; refusing an unsafe patch")
recipe.write_text(source.replace(old, new))
print("Patched GNU M4 1.4.18 for glibc 2.34+ SIGSTKSZ compatibility")
