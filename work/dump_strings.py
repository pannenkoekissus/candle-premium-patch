import sys
from hermes_dec.parsers.hbc_file_parser import HBCReader
r=HBCReader()
with open(sys.argv[1],'rb') as f:
    r.read_whole_file(f)
with open(sys.argv[2],'w',encoding='utf-8') as o:
    for i,s in enumerate(r.strings):
        o.write(f"{i}\t{s}\n")
print(len(r.strings), len(r.function_headers))
