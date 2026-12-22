#!/usr/bin/env python3
import sys, json
sys.path.insert(0, '/data/data/com.termux/files/usr/lib/python3.14/site-packages')
from hermes_dec.parsers.hbc_file_parser import HBCReader
from hermes_dec.parsers.hbc_bytecode_parser import parse_hbc_bytecode

BUNDLE='/root/projects/Candle/extracted/work/assets/index.android.bundle'

def load(path=BUNDLE):
    r=HBCReader()
    f=open(path,'rb')
    r._f=f
    r.read_whole_file(f)
    return r

def dump_func(r, fid):
    h=r.function_headers[fid]
    name=r.strings[h.functionName]
    print(f'# function {fid} name={name!r} offset=0x{h.offset:x} size={h.bytecodeSizeInBytes} params={h.paramCount} frame={h.frameSize} regs={getattr(h,"numberRegCount",None)} nonptr={getattr(h,"nonPtrRegCount",None)} flags: overflow={h.overflowed} exc={h.hasExceptionHandler} debug={h.hasDebugInfo} kind={h.kind}')
    for ins in parse_hbc_bytecode(h, r):
        extra=''
        if ins.inst.name in ('LoadConstString','LoadConstStringLongIndex'):
            sid=ins.arg2
            extra=f'  # {r.strings[sid]!r}'
        print(f'{ins.original_pos:04x}: {ins.inst.name} {[getattr(ins,"arg%d"%i) for i in range(1,len(ins.inst.operands)+1)]}{extra}')

if __name__=='__main__':
    r=load()
    if len(sys.argv)>1:
        for x in sys.argv[1:]:
            dump_func(r,int(x))
    else:
        print('funcs',len(r.function_headers),'strings',len(r.strings))
