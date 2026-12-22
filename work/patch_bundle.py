#!/usr/bin/env python3
"""Patch Candle's Hermes v98 JS bundle to force client-side premium license state
and distance entitlement on. Bytecode is edited in place, preserving function
headers and file offsets.
"""
import struct, sys
sys.path.insert(0, '/data/data/com.termux/files/usr/lib/python3.14/site-packages')
from hermes_dec.parsers.hbc_file_parser import HBCReader

SRC = '/root/projects/Candle/extracted/work/assets/index.android.bundle'
DST = '/root/projects/Candle/work/index.android.bundle.patched'

def u8(x): return struct.pack('<B', x)
def u16(x): return struct.pack('<H', x)
def u32(x): return struct.pack('<I', x)

# Hermes HBC v98 encodings used below (verified against the original bundle).
# Operand order matters:
#   GetById       [dst, obj, cache, stringId]
#   PutByIdStrict [obj, value, cache, stringId]
#   PutByValStrict[obj, key, value]
#   JmpTrue/JmpFalse [addr8, reg]   (target is relative to instruction start)
#   Jmp            [addr8]

def ins_get_by_id(dst, obj, cache, sid):
    return u8(69) + u8(dst) + u8(obj) + u8(cache) + u16(sid)

def ins_put_by_id_strict(obj, val, cache, sid):
    return u8(75) + u8(obj) + u8(val) + u8(cache) + u16(sid)

def ins_put_by_val_strict(obj, key, val):
    return u8(97) + u8(obj) + u8(key) + u8(val)

def ins_new_object(dst):
    return u8(4) + u8(dst)

def ins_load_const_string(dst, sid):
    return u8(144) + u8(dst) + u16(sid)

def ins_load_const_u8(dst, val):
    return u8(139) + u8(dst) + u8(val)

def ins_load_const_true(dst):
    return u8(149) + u8(dst)

def ins_ret(reg):
    return u8(118) + u8(reg)

def ins_jmp_true(off, reg):
    return u8(176) + u8(off & 0xff) + u8(reg)

def ins_jmp_false(off, reg):
    return u8(178) + u8(off & 0xff) + u8(reg)

def ins_unreachable():
    return u8(0)

def find_large_header(r, orig, name_id):
    """Locate a function's real 40-byte HBC v98 large header.

    The small header table near 0x80 stores a pointer (low offset bits plus
    high bits in functionName) to the actual 40-byte LargeFunctionHeader
    records in the file. Those records can be found uniquely by matching
    the first eight u32 metadata fields. Cache bytes start at +32:
      +32 readCacheSize   u8
      +33 writeCacheSize  u8
      +34 privateName     u8
      +35 padding         u8
      +36 flags           u32
    """
    h = r.function_headers[name_id]
    fields = [
        h.offset, h.paramCount, getattr(h, 'loopDepth', 0),
        h.bytecodeSizeInBytes, h.functionName, h.numberRegCount,
        h.nonPtrRegCount, h.frameSize,
    ]
    pat = struct.pack('<8I', *fields)
    hits = []
    start = 0
    while True:
        p = orig.find(pat, start)
        if p < 0:
            break
        hits.append(p)
        start = p + 1
    assert len(hits) == 1, (name_id, fields, [hex(x) for x in hits])
    return hits[0], h

def main():
    with open(SRC, 'rb') as f:
        orig = f.read()
    r = HBCReader(); f = open(SRC, 'rb'); r._f = f; r.read_whole_file(f)

    def sid(s):
        ids = [i for i, x in enumerate(r.strings) if x == s]
        assert len(ids) == 1, (s, ids)
        return ids[0]

    str_userProfile = sid('userProfile')
    str_licenseInfo = sid('licenseInfo')
    str_isActive = sid('isActive')
    print('string ids', str_userProfile, str_licenseInfo, str_isActive)

    data = bytearray(orig)

    # ---- Raw 40-byte function-header addresses ----
    hdr_user, h = find_large_header(r, orig, 12889)
    assert r.strings[h.functionName] == 'useUser'
    hdr_dist, h2 = find_large_header(r, orig, 34198)
    assert r.strings[h2.functionName] == 'hasDistanceEntitlement'
    hdr_limit, h3 = find_large_header(r, orig, 34593)
    assert r.strings[h3.functionName] == 'getDailyQuestionLimit'
    print('headers: useUser=0x%x dist=0x%x dailyLimit=0x%x' %
          (hdr_user, hdr_dist, hdr_limit))
    print('useUser header pre-edit cache/flags:', orig[hdr_user + 32:hdr_user + 40].hex())

    # ---- Patch useUser (_fun12889) ----
    # Original prologue (0x00..0x17) resolves the UserContext value into r1.
    # New tail:
    #   r2 = r1.userProfile                    ; GetById (read cache 0)
    #   if (!r2) return r1                     ; JmpFalse to Ret
    #   r3 = r2.licenseInfo                    ; GetById (read cache 1)
    #   if (r3) goto haveLicense               ; JmpTrue
    #   r3 = {}                                ; NewObject (handles missing licenseInfo)
    #   r2.licenseInfo = r3                    ; PutByIdStrict (write cache 0)
    # haveLicense:
    #   r5 = true
    #   r3.isActive = r5                       ; PutByIdStrict (write cache 1)
    #   return r1
    assert h.bytecodeSizeInBytes == 61
    base = h.offset
    prefix = bytes(data[base:base + 0x18])

    tail = bytearray()
    pos = 0x18

    tail += ins_get_by_id(2, 1, 0, str_userProfile)          # 6 -> 0x1e
    pos += 6; assert pos == 0x1e

    jmp_false_pos = pos
    tail += ins_jmp_false(0, 2)                              # 3 -> 0x21
    pos += 3; assert pos == 0x21

    tail += ins_get_by_id(3, 2, 1, str_licenseInfo)          # 6 -> 0x27
    pos += 6; assert pos == 0x27

    jmp_true_pos = pos
    tail += ins_jmp_true(0, 3)                               # 3 -> 0x2a
    pos += 3; assert pos == 0x2a

    tail += ins_new_object(3)                                # 2 -> 0x2c
    pos += 2; assert pos == 0x2c

    tail += ins_put_by_id_strict(2, 3, 0, str_licenseInfo)   # 6 -> 0x32
    pos += 6; assert pos == 0x32

    have_license_pos = pos
    tail += ins_load_const_true(5)                           # 2 -> 0x34
    pos += 2; assert pos == 0x34

    tail += ins_put_by_id_strict(3, 5, 1, str_isActive)      # 6 -> 0x3a
    pos += 6; assert pos == 0x3a

    ret_pos = pos
    tail += ins_ret(1)                                       # 2 -> 0x3c
    pos += 2; assert pos == 0x3c

    # Resolve branch offsets (Hermes Addr8 is relative to instruction start).
    def patch_jump(buf, tail_start, instr_pos, target):
        off = target - instr_pos
        assert -128 <= off <= 127, (instr_pos, target, off)
        idx = instr_pos - tail_start
        buf[idx + 1] = off & 0xff

    patch_jump(tail, 0x18, jmp_false_pos, ret_pos)            # ret when userProfile is falsy
    patch_jump(tail, 0x18, jmp_true_pos, have_license_pos)    # skip object creation if present

    while pos < h.bytecodeSizeInBytes:
        tail += ins_unreachable(); pos += 1
    assert pos == h.bytecodeSizeInBytes
    assert len(tail) == h.bytecodeSizeInBytes - 0x18
    data[base:base + h.bytecodeSizeInBytes] = prefix + bytes(tail)

    # PutByIdStrict uses the write-cache namespace; the original header has
    # writeCacheSize=0. We use cache indices 0 and 1, so set it to 2.
    assert orig[hdr_user + 32] == 3 and orig[hdr_user + 33] == 0
    data[hdr_user + 33] = 2

    # ---- Patch hasDistanceEntitlement (_fun34198) -> always true ----
    assert h2.bytecodeSizeInBytes == 81
    base2 = h2.offset
    new2 = bytearray(ins_load_const_true(0) + ins_ret(0))
    new2 += ins_unreachable() * (h2.bytecodeSizeInBytes - len(new2))
    data[base2:base2 + h2.bytecodeSizeInBytes] = new2

    # ---- Patch getDailyQuestionLimit (_fun34593) -> always 3 ----
    # Premium DAILY_QUESTION_LIMIT is 3; free is 2 (or 3 only after 200
    # lifetime answers). Force the function to return 3 for all users.
    assert h3.bytecodeSizeInBytes == 139
    base3 = h3.offset
    new3 = bytearray(ins_load_const_u8(0, 3) + ins_ret(0))
    new3 += ins_unreachable() * (h3.bytecodeSizeInBytes - len(new3))
    data[base3:base3 + h3.bytecodeSizeInBytes] = new3

    # HBC file ends with SHA1 of everything before the trailing 20-byte digest.
    import hashlib
    data[-20:] = hashlib.sha1(bytes(data[:-20])).digest()
    with open(DST, 'wb') as f:
        f.write(data)
    print('wrote', DST, len(data))

if __name__ == '__main__':
    main()
