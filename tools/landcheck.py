import struct,collections,tes4
from tes4 import z
R=tes4.load();B={r.id:r for r in R};cells={r.id:r for r in R if r.type=='CELL'}
lt={r.id:r.d() for r in R if r.type=='LTEX'};an=collections.defaultdict(list)
print('LTEX without ICON',[(hex(i),z(d[b'EDID'])) for i,d in lt.items() if not d.get(b'ICON',b'\0').strip(b'\0')])
have=set()
for r in R:
    if r.type!='LAND' or r.world!=0x3c:continue
    g=struct.unpack_from('<ii',cells[r.cell].d()[b'XCLC']);have.add(g);s=list(tes4.subs(r.data()));k=[a for a,_ in s]
    for w in(b'DATA',b'VNML',b'VHGT'):
        if w not in k:an['no '+w.decode()].append(g)
    if b'VCLR' not in k:an['no VCLR'].append(g)
    q=collections.Counter()
    for i,(a,b) in enumerate(s):
        if a in(b'BTXT',b'ATXT'):
            f,qd,_,ly=struct.unpack('<IBBh',b);q[qd,a]+=1
            if f==0:an[a.decode()+' null'].append(g)
            elif f not in lt:an[a.decode()+' unknown '+hex(f)].append(g)
            if a==b'ATXT' and (i+1>=len(s) or s[i+1][0]!=b'VTXT'):an['ATXT w/o VTXT'].append(g)
        if a==b'VTXT':
            if not b:an['empty VTXT'].append(g)
            if any(struct.unpack_from('<H',b,o)[0]>288 for o in range(0,len(b),8)):an['VTXT pos>288'].append(g)
    for qd in range(4):
        if not q[qd,b'BTXT']:an['quad w/o BTXT'].append(g)
        if q[qd,b'ATXT']>8:an['>8 layers'].append(g)
near=lambda g:10<=g[0]<=31 and -45<=g[1]<=-24
for k,v in an.items():print(k,'total',len(v),'near Leyawiin',sum(map(near,v)),'near IC',sum(1 for g in v if -7<=g[0]<=12 and 9<=g[1]<=28),v[:3])
print('cells w/o land',[g for g in (struct.unpack_from('<ii',c.d()[b'XCLC']) for c in cells.values() if c.world==0x3c and b'XCLC' in c.d()) if g not in have][:5])
