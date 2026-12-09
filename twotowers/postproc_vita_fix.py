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
# (v115) the characters' shadow volumes off unless TT_SHADOWS=1: 0x30360 takes the way out it has for a
# character with no shadow (obj+0x5F8 == 0 -> loc_00030518) also when tt_shadows_off() (native_hot.c)
old = ("    KMEM32(L_esp + 0x5C) = 0;\n"
       "    if (CMP_EQ(_fa, _fb)) goto loc_00030518; /* je: equal / zero */\n")
new = ("    KMEM32(L_esp + 0x5C) = 0;\n"
       "    if (CMP_EQ(_fa, _fb) || tt_shadows_off()) goto loc_00030518; /* je: equal / zero (v115: or the shadows off) */\n")
sh = 0
for f in glob.glob(os.path.join(gen, "recomp_0*.c")):
    s = open(f).read()
    if "void sub_00030360(void)" in s and old in s:
        i = s.index("void sub_00030360(void)")
        j = s.index(old, i)
        s = s[:j] + new + s[j + len(old):]
        s = s.replace("void sub_00030360(void)", "extern int tt_shadows_off(void);\nvoid sub_00030360(void)", 1)
        open(f, "w").write(s)
        sh += 1
print("current bone buffer per thread: %d accesses; shadows switch: %d" % (n, sh))
