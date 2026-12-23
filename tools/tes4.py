"""Minimal read-only TES4 plugin reader used by the Cyrodiil pilot tools."""
import struct, zlib
import config
OB = config.need(config.OBLIVION, "Oblivion.esm")
def subs(b):
    p = 0; big = None
    while p + 6 <= len(b):
        t = b[p:p+4]; n = struct.unpack_from('<H', b, p+4)[0]; p += 6
        if t == b'XXXX': big = struct.unpack_from('<I', b, p)[0]; p += n; continue
        if big is not None: n = big; big = None
        yield t, b[p:p+n]; p += n
def z(b): return b.split(b'\0')[0].decode('cp1252')
class Rec:
    __slots__ = ('type','flags','id','raw','world','cell','grp')
    def data(s):
        b = s.raw[20:]
        return zlib.decompress(b[4:]) if s.flags & 0x40000 else b
    def d(s):
        o = {}
        for a, b in subs(s.data()): o.setdefault(a, b)
        return o
def load(fn=OB, skip=(b'INFO', b'DIAL', b'QUST')):
    d = open(fn, 'rb').read(); out = []
    def walk(p, e, w, c, g0):
        while p < e:
            t = d[p:p+4]; n, f, i = struct.unpack_from('<III', d, p+4)
            if t == b'GRUP':
                l = struct.unpack_from('<I', d, p+8)[0]; g = struct.unpack_from('<i', d, p+12)[0]
                if not (g == 0 and d[p+8:p+12] in skip):
                    walk(p+20, p+n, l if g == 1 else w, l if g in (6,8,9,10) else c, g)
                p += n; continue
            r = Rec(); r.type = t.decode(); r.flags = f; r.id = i; r.raw = d[p:p+20+n]; r.world = w; r.cell = c; r.grp = g0
            out.append(r); p += 20 + n
    walk(0, len(d), None, None, 0)
    return out
