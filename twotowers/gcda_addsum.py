# (v262) __gcov_info_to_gcda (the freestanding libgcov used on the Vita) writes no OBJECT_SUMMARY record;
# without one GCC reads no counts at all (-fprofile-use then only switches on its profile flags).
# Usage: python3 gcda_addsum.py <pgo dir from the Vita> <output dir>; TT_PGO_DIR = the output dir.
# add an OBJECT_SUMMARY (runs, sum_max) to .gcda files written by __gcov_info_to_gcda (which writes none)
import sys, struct, os, glob
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for f in glob.glob(os.path.join(src, '*.gcda')):
    b = open(f, 'rb').read()
    hdr, rest = b[:16], b[16:]
    # scan records for max arc counter
    i = 0; mx = 0; has = False
    while i + 8 <= len(rest):
        tag, ln = struct.unpack_from('<Ii', rest, i)
        if ln < 0:
            i += 8; continue
        body = rest[i+8:i+8+ln]
        if tag == 0xa1000000: has = True
        if tag == 0x01a10000 and ln > 0:
            for j in range(0, ln, 8):
                v = struct.unpack_from('<q', body, j)[0]
                mx = max(mx, v)
        i += 8 + ln
    assert i == len(rest) or (i + 4 == len(rest) and rest[i:] == b"\0"*4), (f, i, len(rest))
    runs = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    out = hdr if has else hdr + struct.pack('<IIII', 0xa1000000, 8, runs, mx & 0xffffffff)
    open(os.path.join(dst, os.path.basename(f)), 'wb').write(out + rest)
    print(os.path.basename(f)[-20:], 'max', mx, 'had' if has else 'added')
