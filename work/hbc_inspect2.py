#!/usr/bin/env python3
import sys
sys.path.insert(0, '/data/data/com.termux/files/usr/lib/python3.14/site-packages')
from hermes_dec.parsers.hbc_file_parser import HBCReader
from hermes_dec.parsers.hbc_bytecode_parser import parse_hbc_bytecode
path=sys.argv[1]
r=HBCReader(); f=open(path,'rb'); r._f=f; r.read_whole_file(f)
for a in sys.argv[2:]:
    fid=int(a); h=r.function_headers[fid]
    print(f'# {fid} {r.strings[h.functionName]} off=0x{h.offset:x} size={h.bytecodeSizeInBytes} frame={h.frameSize}')
    for ins in parse_hbc_bytecode(h,r):
        extra=''
        if ins.inst.name in ('LoadConstString','LoadConstStringLongIndex'):
            extra=f'  # {r.strings[ins.arg2]!r}'
        print(f'{ins.original_pos:04x}: {ins.inst.name} {[getattr(ins,"arg%d"%i) for i in range(1,len(ins.inst.operands)+1)]}{extra}')
