"""Where is each used tree model's base? Compares NIF vertex bounds with how PC/Sky/Bloodmoon placed the same object relative to land.
Developer tool, needs sky_main in settings.ini: rerun it after changing palette.py or supporting a new Tamriel Data version. The results ship in data/."""
import struct,os,collections,statistics as st,re,sys
import tes3,config,palette
from tes3 import z
used={m:palette.model[m] for m in palette.trees()}
def land(fn):
    d=open(fn,'rb').read();p=0;H={}
    while p<len(d):
        t=d[p:p+4];n=struct.unpack_from('<I',d,p+4)[0]
        if t==b'LAND':
            q=p+16;g=v=None
            while q<p+16+n:
                a=d[q:q+4];m=struct.unpack_from('<I',d,q+4)[0]
                if a==b'INTV':g=struct.unpack_from('<ii',d,q+8)
                if a==b'VHGT':v=d[q+8:q+8+m]
                q+=8+m
            if v:
                b=struct.unpack_from('<f',v)[0];dl=struct.unpack_from('<4225b',v,4);h=[]
                for r in range(65):
                    b+=dl[r*65];c=b;row=[c*8]
                    for k in range(1,65):c+=dl[r*65+k];row.append(c*8)
                    h.append(row)
                H[g]=h
        p+=16+n
    return H
off=collections.defaultdict(list)
SKY=config.need(config.SKYMAIN,'Sky_Main.esm')
for fn in(tes3.FILES[4],tes3.FILES[2],SKY):
    H=land(fn)
    for t,s in tes3.load(fn,('CELL',)):
        cur=None;sc=1
        for a,b in s:
            if a=='FRMR':cur=None;sc=1
            elif a=='NAME':cur=z(b).lower()
            elif a=='XSCL':sc=struct.unpack('<f',b)[0]
            elif a=='DATA' and len(b)==24 and cur in used:
                x,y,zz=struct.unpack_from('<3f',b);g=(int(x//8192),int(y//8192))
                if g in H:
                    i=min(63,int((x-g[0]*8192)/128));j=min(63,int((y-g[1]*8192)/128));off[cur].append((zz-H[g][j][i])/sc)
from nifbounds import nif
import json
size={k:(lambda b:round(b[1]-b[0]) if b else 1200)(nif(m.replace('\\','/'))) for k,m in used.items()}
json.dump(size,open(config.DATA+'/treesize.json','w'),indent=0,sort_keys=True)
lift={};src=collections.Counter()
for k,m in used.items():
    b=nif(m.replace('\\','/'));o=off.get(k,[])
    if len(o)>=4:lift[k]=round(st.median(o),1);src['copied from hand placement']+=1
    elif b:lift[k]=round(-.88*b[0],1) if b[0]<0 else round(-b[0],1);src['from mesh base']+=1
    else:raise SystemExit('no height for '+k)
json.dump(lift,open(config.DATA+'/treelift.json','w'),indent=0,sort_keys=True)
print(dict(src),'raised >100:',sum(v>100 for v in lift.values()),'of',len(lift))
print({k:v for k,v in lift.items() if 'palm' in k or k.endswith('pine1snow_01') or 'bw_' in k or 'hl_' in k})
