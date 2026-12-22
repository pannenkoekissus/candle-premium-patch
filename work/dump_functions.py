import sys
from hermes_dec.parsers.hbc_file_parser import HBCReader
r=HBCReader()
with open(sys.argv[1],'rb') as f:
    r.read_whole_file(f)
with open(sys.argv[2],'w',encoding='utf-8') as o:
    for i,h in enumerate(r.function_headers):
        name=r.strings[h.functionName]
        o.write(f"{i}\t{name}\t{h.paramCount}\t{h.bytecodeSizeInBytes}\t{int(h.kind)}\n")
print(len(r.function_headers))
