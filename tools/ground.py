"""Does every plant stand in the ground? Each model has a foot: the lowest points of its wood all around. On a slope, or where a model has its
origin somewhere else than expected, parts of the foot hang in the air. And palms that lean far over can run through a rise of the ground and come out again.
build_trees.py uses this after all planting: see sit(). As a developer tool, python ground.py WORLD [-l] measures every plant of a finished world and lists what is wrong."""
import math,collections
import plantnif
STEM=.5 # what is at least this tall, compared with the tallest piece, is a stem; lower twigs may hang below it
DEEP=4 # units that the foot reaches into the ground
_f={}
def pieces(S):
    "points, their neighbours, what hangs together, and the edges where the surface ends"
    V={};P=[];up=[];E=collections.Counter()
    def f(i):
        while up[i]!=i:up[i]=up[up[i]];i=up[i]
        return i
    for pts,tr in S:
        ix=[]
        for p in pts:
            k=tuple(round(x,1) for x in p)
            if k not in V:V[k]=len(P);P.append(p);up.append(V[k])
            ix.append(V[k])
        for t in tr:
            a,b,c=(ix[i] for i in t)
            if len({a,b,c})<3:continue
            for u,w in((a,b),(b,c),(a,c)):E[min(u,w),max(u,w)]+=1;up[f(u)]=f(w)
    C=collections.defaultdict(list)
    for i in sorted({i for e in E for i in e}):C[f(i)].append(i)
    near=collections.defaultdict(set)
    for u,w in sorted(E):near[u].add(w);near[w].add(u)
    return P,near,sorted(C.values(),key=lambda c:c[0]),{e for e,n in E.items() if n==1}
def parts(m):
    """the wood of a model. Leaves are what has a see-through picture; but the red maple has one on the lower half of its trunk, too. So whatever large piece with such a picture reaches far below
    the rest is wood as well."""
    whole=plantnif.triangles(m);wood=plantnif.triangles(m,True) or whole;P,near,C,cut=pieces(wood)
    if wood is whole:return P,near,C,cut
    Q,nq,D,cq=pieces(whole);hi=max(p[2] for p in Q);lo=min(P[i][2] for c in C for i in c);H=hi-lo;n=len(P)
    for c in D:
        u,v=min(Q[i][2] for i in c),max(Q[i][2] for i in c)
        if len(c)>=20 and u<lo-.1*H and v-u>.15*H and max(math.hypot(Q[i][0],Q[i][1]) for i in c)<.25*H:
            at={i:len(P)+k for k,i in enumerate(c)};P+=[Q[i] for i in c];C.append([at[i] for i in c])
            for i in c:near[at[i]]={at[k] for k in nq[i]}
            cut|={(at[u],at[w]) for u,w in cq if u in at}
    return P,near,C,cut
def foot(m):
    "(foot points, trunk points higher up, height of the plant)"
    if m not in _f:
        P,near,C,cut=parts(m);span=[(min(P[i][2] for i in c),max(P[i][2] for i in c)) for c in C];big=max(v-u for u,v in span);lo=min(u for u,v in span if v-u>=big*STEM);hi=max(p[2] for q,_ in plantnif.triangles(m) for p in q);H=hi-lo;F=set();stem=[c for c,(u,v) in zip(C,span) if v-u>=big*STEM and u<lo+.05*H];low=[P[i] for c in stem for i in c if P[i][2]<lo+.08*H]
        cx,cy=(sum(p[k] for p in low)/len(low) for k in(0,1));reach=max(math.hypot(p[0]-cx,p[1]-cy) for p in low)*1.3+30 # other pieces belong to the foot only if they are as near as the stem's own
        base=stem+[c for c,(u,v) in zip(C,span) if v-u<big*STEM and lo-.05*H<u<lo+.05*H and all(math.hypot(P[i][0]-cx,P[i][1]-cy)<reach for i in c if P[i][2]<u+.12*H)]
        for c in base:
            l=min(P[i][2] for i in c)
            for i in c: # an end that points down: nothing it hangs together with reaches lower
                if P[i][2]<l+.12*H and all(P[k][2]>P[i][2]-1 for k in near[i]):F.add(i)
        owner={i:n for n,c in enumerate(base) for i in c};rim=[(u,w) for u,w in sorted(cut) if u in owner and max(P[u][2],P[w][2])<min(P[i][2] for i in base[owner[u]])+.05*H]
        F|={i for e in rim for i in e};mid=[tuple((x+y)/2 for x,y in zip(P[u],P[w])) for u,w in rim if math.dist(P[u],P[w])>60] # where the trunk is cut off, all around
        top=max(P[i][2] for i in F);bands=collections.defaultdict(list) # the middle of the stem at 14 heights, from about a man's height on
        for c,(u,v) in zip(C,span):
            if v-u>=big*STEM:
                for i in c:
                    if P[i][2]>top+220:bands[int((P[i][2]-top)/H*14)].append(P[i])
        T=[tuple(sum(q[k] for q in l)/len(l) for k in(0,1,2)) for _,l in sorted(bands.items())]
        T=[tuple(u+(v-u)*k/4 for u,v in zip(p,q)) for p,q in zip(T,T[1:]) for k in range(4)]+T[-1:] # and between them: a rise of the ground may be narrow
        _f[m]=[P[i] for i in sorted(F)]+mid,T,H
    return _f[m]
def gap(ht,F,x,y,z,s,a):
    "how far the foot hangs above the ground at worst; None where there is no ground"
    c,n=math.cos(a),math.sin(a);w=-1e9
    for p in F:
        h=ht(x+s*(c*p[0]+n*p[1]),y+s*(c*p[1]-n*p[0]))
        if h is None:return None
        w=max(w,z+s*p[2]-h)
    return w
# This oak was made for one hillside: one of its roots ends in the air, pointing up. Its sisters are level all around.
INSTEAD={'t_cyr_floragc_treeoak_02':'t_cyr_floragc_treeoak_01'}
def at(p,x,y,s,c,n):return x+s*(c*p[0]+n*p[1]),y+s*(c*p[1]-n*p[0])
def clear(ht,T,x,y,z,s,a):
    "the least height of the middle of the stem above the ground"
    c,n=math.cos(a),math.sin(a);w=1e9
    for p in T:
        h=ht(*at(p,x,y,s,c,n))
        if h is not None:w=min(w,z+s*p[2]-h)
    return w
FREE=45 # so far the middle of a stem stays above the ground, at its usual size: about half its width
def sit(ht,model,m,x,y,z,s,a,lift,small,others):
    """Where a plant has to stand so that its whole foot is in the ground: (model, z, size, direction, what was done), or None if it stands well. ht: height of the ground at a spot. small: a bush or fern.
    others: plants with a straight stem, for spots where this one does not fit in any direction."""
    g=ht(x,y);was=m;m=INSTEAD.get(m,m)
    if m!=was:z+=(lift[m]-lift[was])*s
    F,T,H=foot(model[m])
    if g is None or (w:=gap(ht,F,x,y,z,s,a)) is None:return None
    down=lambda m2,s2,a2,z2:z2-max(0,(gap(ht,foot(model[m2])[0],x,y,z2,s2,a2) or -DEEP)+DEEP)
    if small:return None if w<=0 else (m,max(down(m,s,a,z),min(z,g+lift[m]*s-.3*H*s)),s,a,'bushes lowered')
    def bad(m2,s2,a2,z2): # how much deeper it goes than it would on level ground, beyond a seventh of its height; and how far the stem dives into the ground
        F2,T2,H2=foot(model[m2]);return max(0,min(z if m2==m else 1e9,g+lift[m2]*s2,g-s2*max(p[2] for p in F2)-DEEP)-z2-(.14*H2*s2+20))+3*max(0,FREE*s2-clear(ht,T2,x,y,z2,s2,a2))
    q=z if w<=0 else down(m,s,a,z);b=bad(m,s,a,q)
    if not b:return None if w<=0 and m==was else (m,q,s,a,'lowered' if m==was else 'an oak with level roots instead')
    best=None
    for m2,s2 in[(m,s)]+[(o,s) for o in others if o!=m]:
        for k in(0,1,11,2,10,3,9,4,8,5,7,6):
            a2=(a+k*math.tau/12)%math.tau;z2=down(m2,s2,a2,z if m2==m else g+lift[m2]*s2);v=bad(m2,s2,a2,z2)
            if best is None or v<best[0]-.01:best=v,m2,z2,s2,a2
            if v==0:break
        if best[0]==0:break
    v,m2,z2,s2,a2=best;return m2,z2,s2,a2,('turned' if m2==m else 'replaced')+(' (still not perfect)' if v>15 else '')
if __name__=='__main__':
    import sys,struct,json,config,palette,tes4;from tes4 import z
    R=tes4.load(sys.argv[1]);B={r.id:r for r in R};LIFT=json.load(open(config.DATA+'/treelift.json'));L={};n=0;air=[];sunk=[]
    for r in R:
        if r.type=='LAND' and r.world==0x3c and b'VHGT' in r.d():
            v=r.d()[b'VHGT'];q=struct.unpack_from('<f',v)[0];dl=struct.unpack_from('<1089b',v,4);l=[]
            for row in range(33):
                q+=dl[row*33];c=q;l.append([c*8])
                for k in range(1,33):c+=dl[row*33+k];l[-1].append(c*8)
            L[struct.unpack_from('<ii',B[r.cell].d()[b'XCLC'])]=l
    def ht(x,y):
        g=(math.floor(x/4096),math.floor(y/4096));l=L.get(g)
        if not l:return None
        fx,fy=(x-g[0]*4096)/128,(y-g[1]*4096)/128;i,j=min(31,int(fx)),min(31,int(fy));u,v=fx-i,fy-j
        return (l[j][i]*(1-u)+l[j][i+1]*u)*(1-v)+(l[j+1][i]*(1-u)+l[j+1][i+1]*u)*v
    for r in R:
        if r.type!='REFR' or r.world!=0x3c:continue
        d=r.d();t=B.get(struct.unpack('<I',d[b'NAME'])[0]);m=z(t.d().get(b'EDID',b''))[4:] if t and t.type=='STAT' else ''
        if m not in LIFT:continue
        x,y,q,_,_,a=struct.unpack('<6f',d[b'DATA']);s=struct.unpack('<f',d[b'XSCL'])[0];F,T,_=foot(palette.model[m]);g=gap(ht,F,x,y,q,s,a)
        if g is None:continue
        n+=1;e=('%06x'%r.id,m,round(x),round(y),round(q))
        if g>5:air.append((round(g),*e))
        if (k:=clear(ht,T,x,y,q,s,a))<20*s:sunk.append((round(k),*e))
    print('plants',n,'| foot above the soil',len(air),'(most stand on rocks; low bushes may keep a little)','| stem dives into the soil',len(sunk))
    if '-l' in sys.argv:
        for w,l in(('above',sorted(air,reverse=True)),('dives',sorted(sunk))):
            for e in l:print(w,*e)
