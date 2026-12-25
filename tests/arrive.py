"""python tests/arrive.py [world.esm]: does any door put the player below the ground? Oblivion lifts them up in such a case, OpenMW lets them fall."""
import sys,struct;sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import tes4,config;from tes4 import z
R=tes4.load(sys.argv[1] if len(sys.argv)>1 else config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R};grid={};H={}
for r in R:
    if r.type=='CELL' and r.world and b'XCLC' in r.d():grid[r.id]=(r.world,*struct.unpack_from('<ii',r.d()[b'XCLC']))
for r in R:
    if r.type=='LAND' and r.cell in grid and b'VHGT' in r.d():
        v=r.d()[b'VHGT'];o=struct.unpack_from('<f',v)[0];h=[];row=o
        for y in range(33):
            row+=struct.unpack_from('<b',v,4+y*33)[0];a=row;l=[a]
            for x in range(1,33):a+=struct.unpack_from('<b',v,4+y*33+x)[0];l.append(a)
            h.append([k*8 for k in l])
        H[grid[r.cell]]=h
def ground(w,x,y):
    p=B[w].d().get(b'WNAM') # a city shows the land of the country around it
    if p and (p:=struct.unpack('<I',p)[0]) in B:w=p
    g=(w,int(x//4096),int(y//4096))
    if g not in H:return None
    u,v=(x%4096)/128,(y%4096)/128;i,j=min(31,int(u)),min(31,int(v));u-=i;v-=j;h=H[g]
    return (h[j][i]*(1-u)+h[j][i+1]*u)*(1-v)+(h[j+1][i]*(1-u)+h[j+1][i+1]*u)*v
n=0;L=[]
for r in R:
    if r.type=='REFR' and b'XTEL' in r.d():
        t,x,y,h,*_=struct.unpack_from('<I6f',r.d()[b'XTEL']);d=B[t]
        if d.world:
            n+=1;g=ground(d.world,x,y)
            if g is None:L.append((9999,'no land',r,d,h))
            elif g-h>12:L.append((g-h,'below ground',r,d,h))
print('doors that lead outdoors',n)
for q,w,r,d,h in sorted(L,key=lambda e:-e[0]):print('%06x'%r.id,'->','%06x'%d.id,w,round(q),'z',round(h),z(B[d.world].d()[b'EDID']),'from',z(B[r.cell].d().get(b'EDID',b'')) or 'outdoors','door z',round(struct.unpack_from('<3f',d.d()[b'DATA'])[2]))
