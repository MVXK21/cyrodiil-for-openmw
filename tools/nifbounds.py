"""Lowest and highest vertex of a Tamriel Data or Morrowind mesh."""
import struct,re
import config
def nif(path):
    b=config.mesh(path)
    if b is None:return None
    lo,hi=[],[];T=(0,0,0);R=(1,0,0,0,1,0,0,0,1);S=1
    for m in re.finditer(rb'\x0a\0\0\0NiTriShape|\x0e\0\0\0NiTriShapeData|\x0b\0\0\0NiTriStrips|\x0f\0\0\0NiTriStripsData',b):
        n=m.group()[4:];e=m.end()
        if b[e:e+4]==b'Data':continue
        try:
            if n.endswith(b'Data'):
                k,has=struct.unpack_from('<HI',b,e)
                if not has or not k:continue
                v=struct.unpack_from('<%df'%(k*3),b,e+6);zs=[S*(R[6]*v[i]+R[7]*v[i+1]+R[8]*v[i+2])+T[2] for i in range(0,k*3,3)];lo.append(min(zs));hi.append(max(zs))
            else:
                l=struct.unpack_from('<I',b,e)[0]
                if l>200:continue
                o=e+4+l+8+2;T=struct.unpack_from('<3f',b,o);R=struct.unpack_from('<9f',b,o+12);S=struct.unpack_from('<f',b,o+48)[0]
        except struct.error:pass
    return (min(lo),max(hi)) if lo else None
