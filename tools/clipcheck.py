import math
import sys,struct,collections,re,time,json
sys.path.insert(0,'.')
import tes4,collide,tes3,config;from tes4 import z
if __name__=='__main__':
    t0=time.time();R=tes4.load(sys.argv[1] if len(sys.argv)>1 else config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R};K={r.id for r in R if r.type=='WRLD' and r.d().get(b'WNAM')==struct.pack('<I',0x3c)}|{0x3c}
    refs=[];trees=[];S={r.id:z(r.d()[b'MODL']) for r in R if r.type=='STAT' and 0x800000<=r.id<0x900000}
    for r in R:
        if r.type=='REFR' and r.world in K:
            d=r.d();n=struct.unpack('<I',d[b'NAME'])[0];sc=struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1;p=struct.unpack('<6f',d[b'DATA'])
            if n in S:trees.append((r.world,S[n],p,sc,r.id));continue
            t=B.get(n)
            if t and t.type in('STAT','DOOR','ACTI'):
                m=z(t.d().get(b'MODL',b'\0')).lower()
                if re.match(r'architecture|dungeons',m):refs.append((r.world,m,p,sc))
    print('load %.0f'%(time.time()-t0));t0=time.time();b=collide.Buildings(refs);print('voxels %.0f s, skipped refs %d'%(time.time()-t0,sum(b.skipped.values())),b.skipped.most_common(8));t0=time.time()
    P={m:collide.treepoints(m.replace('\\','/')) for m in{t[1] for t in trees}};print('tree models',len(P),'failed',[m for m,p in P.items() if not p]);print({m[-22:]:(len(p[0]),len(p[1]),round(p[2]),round(p[3])) for m,p in P.items() if p and('palm' in m.lower())})
    W={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'};c=collections.Counter();n=0;L=[]
    for w,m,p,sc,i in trees:
        q=P[m]
        if not q:continue
        E=b.near(w,p[0],p[1],q[2]*sc)
        if not E:continue
        n+=1;M=collide.rot(0,0,p[5]);f=lambda v:tuple(sum(M[a][k]*v[k] for k in range(3))*sc+p[a] for a in range(3));base=min(v[2] for v in q[0])
        th=sum(b.hit(E,f(v)) for v in q[0] if (v[2]-base)*sc>100);lh=sum(b.hit(E,f(v)) for v in q[1])/len(q[1])
        tall=q[3]*sc>=350;hm=[e for e in E if any(b.hit([e],f(v)) for v in q[0]+q[1])] if th or lh>.06 else []
        if th or lh>.06:
            c[W[w],('tall ' if tall else 'low ')+('trunk' if th else 'leaves')]+=1
            if th or tall:L.append((W[w],'TRUNK' if th else 'leaves',th,round(lh,2),re.sub(r'.*\\\\','',m),round(q[3]*sc),[round(v) for v in p[:3]],hex(i),[r_[1].split('\\')[-1] for r_ in refs if r_[0]==w and any(math.dist(r_[2][:3],e[4])<1 for e in hm)][:3]))
    print('near buildings',n,'%.0f s'%(time.time()-t0));print(sorted(c.items(),key=lambda x:-x[1]))
    print(*sorted(L,key=str),sep='\n')
