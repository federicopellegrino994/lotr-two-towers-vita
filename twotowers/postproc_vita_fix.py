#!/usr/bin/env python3
"""(v254) The hand edits the generated code needs on the PS Vita, as a step (idempotent):
the skeleton code's "current bone buffer" global 0x201184 read per thread (TT_K201184, the
register file's spare word; v251: the poses run on two threads at once)."""
import glob, os, sys
gen = sys.argv[1]
n = 0
for f in glob.glob(os.path.join(gen, "recomp_0*.c")):
    s = open(f).read()
    k = s.count("KMEM32(0x201184)")
    if k:
        open(f, "w").write(s.replace("KMEM32(0x201184)", "TT_K201184"))
        n += k
print("current bone buffer per thread: %d accesses" % n)
