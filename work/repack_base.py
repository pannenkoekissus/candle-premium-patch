#!/usr/bin/env python3
"""Repackage base.apk replacing assets/index.android.bundle and classes2.dex.

Preserves all original entries and raw compressed payloads, drops the old
APK signing block, and aligns STORED entries (4 bytes, or 4096 for .so)
using the standard Android alignment extra field (0xd935).
"""
import struct
import zlib
import sys

SRC = '/root/projects/Candle/extracted/base.apk'
OUT = '/root/projects/Candle/patched/base_unaligned.apk'
BUNDLE = '/root/projects/Candle/work/index.android.bundle.patched'
DEX2 = '/root/projects/Candle/work/classes2.patched.dex'

def main():
    with open(SRC, 'rb') as f:
        raw = f.read()
    n = len(raw)
    eocd_pos = raw.rfind(b'PK\x05\x06', max(0, n - 65557))
    assert eocd_pos != -1, 'EOCD not found'
    sig, disk_no, cd_disk, n_disk, n_total, cd_size, cd_offset, comment_len = \
        struct.unpack_from('<4s4H2IH', raw, eocd_pos)
    assert disk_no == 0 and cd_disk == 0 and n_disk == n_total
    assert eocd_pos + 22 + comment_len == n

    entries = []
    pos = cd_offset
    for idx in range(n_total):
        assert raw[pos:pos+4] == b'PK\x01\x02', (idx, pos)
        (sig, ver_made, ver_need, flags, method, mtime, mdate, crc,
         csize, usize, nlen, elen, clen, disk, iattr, eattr, loff) = \
            struct.unpack_from('<4s6H3I5H2I', raw, pos)
        p = pos + 46
        name = raw[p:p+nlen]; p += nlen
        extra = raw[p:p+elen]; p += elen
        comment = raw[p:p+clen]; p += clen
        entries.append(dict(
            ver_made=ver_made, ver_need=ver_need, flags=flags, method=method,
            mtime=mtime, mdate=mdate, crc=crc, csize=csize, usize=usize,
            disk=disk, iattr=iattr, eattr=eattr, loff=loff,
            name=name, extra=extra, comment=comment,
        ))
        pos = p
    assert pos == cd_offset + cd_size

    with open(BUNDLE, 'rb') as f:
        patched_bundle = f.read()
    with open(DEX2, 'rb') as f:
        patched_dex = f.read()
    repl = {
        b'assets/index.android.bundle': patched_bundle,
        b'classes2.dex': patched_dex,
    }

    out = bytearray()
    # Write local headers + data, in central-directory order.
    for e in entries:
        loff = e['loff']
        assert raw[loff:loff+4] == b'PK\x03\x04', (e['name'], loff)
        (lsig, lver, lflags, lmethod, lmtime, lmdate, lcrc,
         lcsize, lusize, lnlen, lelen) = \
            struct.unpack_from('<4s5H3I2H', raw, loff)
        lname = raw[loff+30:loff+30+lnlen]
        lextra = raw[loff+30+lnlen:loff+30+lnlen+lelen]
        assert lname == e['name']
        data_off = loff + 30 + lnlen + lelen
        payload = raw[data_off:data_off + e['csize']]
        assert len(payload) == e['csize']

        method = e['method']
        crc = e['crc']
        csize = e['csize']
        usize = e['usize']
        extra = lextra
        if e['name'] in repl:
            payload = repl[e['name']]
            assert method == 0, e['name']
            crc = zlib.crc32(payload) & 0xffffffff
            csize = len(payload)
            usize = len(payload)

        # Align STORED entries: all to 4 bytes, native libs to 4096.
        new_extra = extra
        if method == 0:
            align = 4096 if e['name'].endswith(b'.so') else 4
            off_base = len(out) + 30 + len(lname) + len(extra)
            need = (align - (off_base % align)) % align
            pad_field = b''
            if need:
                if need >= 4:
                    paylen = need - 4
                else:
                    paylen = need  # adds 4 bytes; total 4+need ≡ need
                pad_field = struct.pack('<HH', 0xD935, paylen) + b'\x00' * paylen
                assert (len(pad_field)) % align == need % align
            new_extra = extra + pad_field
            data_start = len(out) + 30 + len(lname) + len(new_extra)
            assert data_start % align == 0, (e['name'], data_start, align)

        local_off = len(out)
        out += struct.pack('<4s5H3I2H', b'PK\x03\x04', e['ver_need'],
                           e['flags'], method, e['mtime'], e['mdate'],
                           crc, csize, usize, len(lname), len(new_extra))
        out += lname + new_extra
        out += payload
        e['new_off'] = local_off
        e['new_extra'] = new_extra
        e['new_crc'] = crc
        e['new_csize'] = csize
        e['new_usize'] = usize
        e['new_method'] = method

    cd_start = len(out)
    for e in entries:
        out += struct.pack('<4s6H3I5H2I', b'PK\x01\x02',
                           e['ver_made'], e['ver_need'], e['flags'],
                           e['new_method'], e['mtime'], e['mdate'],
                           e['new_crc'], e['new_csize'], e['new_usize'],
                           len(e['name']), len(e['new_extra']),
                           len(e['comment']), e['disk'], e['iattr'],
                           e['eattr'], e['new_off'])
        out += e['name'] + e['new_extra'] + e['comment']
    cd_end = len(out)
    comment = raw[eocd_pos+22:eocd_pos+22+comment_len]
    out += struct.pack('<4s4H2IH', b'PK\x05\x06', 0, 0, n_total, n_total,
                       cd_end - cd_start, cd_start, len(comment)) + comment

    import os
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'wb') as f:
        f.write(out)
    print(f'wrote {OUT} ({len(out)} bytes), entries={n_total}, cd={cd_start}..{cd_end}')

if __name__ == '__main__':
    main()
