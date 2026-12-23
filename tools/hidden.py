"""Which refs does Oblivion keep hidden at game start? Follows enable-parent (XESP) chains, which OpenMW ignores."""
import struct
def hidden(R):
    ref={r.id:r for r in R if r.type in('REFR','ACHR','ACRE')};D={}
    def dis(i,depth=0):
        if i in D:return D[i]
        r=ref[i];v=bool(r.flags&0x800);x=r.d().get(b'XESP')
        if x and depth<20:
            p,f=struct.unpack_from('<IB',x)
            if p in ref:v=dis(p,depth+1)^bool(f&1)
        D[i]=v;return v
    return {i for i in ref if dis(i)}
