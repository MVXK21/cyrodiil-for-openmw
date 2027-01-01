"""What merchants have in stock: reads data/stock.txt and writes scripts/cyrodiil/stock.lua, from which merchants.lua fills the shops. Called by build_items.py.
Every ID is looked up, every merchant only gets what people with their services sell, and every trade is tried out at three levels: see the numbers in work/build.log."""
import collections,math,random,re,struct
import tes3,tes4,config
from tes4 import z
BIT={'WEAP':1,'ARMO':2,'CLOT':4,'BOOK':8,'INGR':0x10,'LOCK':0x20,'PROB':0x40,'LIGH':0x80,'APPA':0x100,'REPA':0x200,'MISC':0x400,'ALCH':0x2000}
def records(ours):
    "every thing there is: ID -> (kind, service, enchanted, script). ours: the finished records of this build"
    I={}
    def add(t,s):
        g=dict(reversed(s));i=tes3.z(g['NAME']).lower();e='ENAM' in g and t!='ALCH';I[i]=(t,BIT[t]|(0x1000 if e else 0),e,bool(tes3.z(g.get('SCRI',b''))))
    for f in tes3.FILES[:4]:
        for t,s in tes3.load(f,tuple(BIT)):add(t,s)
    for r in ours:
        t=r[:4].decode()
        if t in BIT:
            p=16;s=[]
            while p<len(r):n=struct.unpack_from('<I',r,p+4)[0];s.append((r[p:p+4].decode(),r[p+8:p+8+n]));p+=8+n
            add(t,s)
    return I
def make(OB,leveled,entry,people,services,ours,folder):
    "leveled, entry: LIST of build_items.py, list number -> its entries, and the function that adds one; people: Oblivion's person -> our people; services: ours -> what they do"
    bad=[];I=records(ours);name={z(r.d().get(b'EDID',b'')).lower():'*%06x'%r.id for r in OB.values() if r.type=='LVLI'};LIST=leveled
    def leaves(k,lv=1,seen=()):
        for l,e,n in LIST[k][2]:
            if e[:1]=='*':
                if e not in seen:yield from leaves(e,max(lv,l),seen+(e,))
            elif e:
                yield max(lv,l),e
    def things(words,n):
        "{ID or pair of IDs: (level, how many)}"
        o={}
        for w in words:
            w=w.replace('^',' ')if w[0]!='~' else w;m=re.fullmatch(r'(.+?)(?:\*(\d+))?(?:@(\d+))?',w) if w[0]!='~' else re.fullmatch(r'(.+?)()(?:@(\d+))?',w);i,k,l=m[1],int(m[2] or n),int(m[3] or 1)
            if i[0]=='%':
                key=name.get(i[1:].lower())
                if key and key not in LIST:entry(int(key[1:],16)) # no chest and no creature has it
                if key not in LIST:bad.append('Oblivion has no list '+i);continue
                for l2,e in leaves(key):
                    l2=l if m[3] else l2
                    if e not in o or l2<o[e][0]:o[e]=(l2,k)
            elif i[0]=='~':
                kind={'A':('ARMO',),'W':('WEAP',),'C':('CLOT',)}.get(i[1],()) if i[2:3]==':' else ('ARMO','WEAP','CLOT','MISC','ALCH');e=i[3:] if i[2:3]==':' else i[1:];e=e[0]+e[1:].replace('^',' ') # the first ^ is the start of the ID, the others are spaces
                h=[x for x,(t,_,en,s) in I.items() if t in kind and not s and not(en and not x.startswith('cyo_')) and re.search(e,x)]
                if not h:bad.append('nothing fits '+w)
                for x in sorted(h):o[x]=(l,k)
            else:
                i=i.lower()
                if i=='torch':i='light_com_torch_01_128' if 'torch' not in I else i
                if i not in I:bad.append('there is no '+i);continue
                o[i]=(l,k)
        # left and right belong together
        for x in [x for x in o if re.search(r'(?<![a-z])(left|l)(?![a-z])|_l$|l_\d+$',x)]:
            for a,b in(('_l','_r'),('_left','_right'),('l_','r_'),(' left',' right'),('gauntletl','gauntletr'),('pauldronl','pauldronr'),('pauldrl','pauldrr'),('bracerl','bracerr'),('bracel','bracer')):
                k=x.rfind(a);y=x[:k]+b+x[k+len(a):] if k>0 else ''
                if y!=x and y in o:o[x+'+'+y]=o.pop(x);o.pop(y);break
        return o
    P={};S=collections.defaultdict(list);T={};W={};cur=None
    for raw in open(config.DATA+'/stock.txt',encoding='utf8'):
        l=raw.split('#')[0].split()
        if not l:continue
        if l[0]=='pool':cur=('pool',l[1],int(l[2]));P[l[1]]={}
        elif l[0]=='set':t=things(l[3:],1);S[l[1]].append((int(l[2]),t))
        elif l[0]=='trade':cur=('trade',l[1]);T[l[1]]=dict(sets=[x[1:] for x in l[2:]],core=[],picks=[])
        elif l[0]=='seller':W[l[1]]=(l[2],l[3:])
        elif cur[0]=='pool':P[cur[1]].update(things(l,cur[2]))
        elif l[0]=='core':T[cur[1]]['core']=l[1:]
        else:T[cur[1]]['picks']+=l
    if bad:raise SystemExit('stock.txt:\n  '+'\n  '.join(bad))
    # where somebody trades: west, east, or in the middle, where things of both come together
    R=[r for r in OB.values() if r.type=='REFR' and b'XTEL' in r.d()];link=collections.defaultdict(list);ref={r.id:r for r in R};cell={}
    for r in R:
        t=ref.get(struct.unpack('<I',r.d()[b'XTEL'][:4])[0])
        if t:link[r.cell if r.world is None else None].append((t.cell if t.world is None else None,struct.unpack_from('<2f',r.d()[b'XTEL'],4)))
    for r in OB.values():
        if r.type=='ACHR':cell.setdefault(struct.unpack('<I',r.d()[b'NAME'])[0],r)
    def side(i):
        r=cell.get(i)
        if not r:return 'mid'
        p=struct.unpack_from('<2f',r.d()[b'DATA']) if r.world else None;todo=[r.cell];seen=set(todo)
        while p is None and todo:
            c=todo.pop(0)
            for t,q in link[c]:
                if t is None:p=q;break
                if t not in seen:seen.add(t);todo.append(t)
        return 'mid' if p is None else 'west' if p[0]<-20000 or p[1]>120000 else 'east' if p[0]>50000 else 'mid'
    used={};out=[];trial=collections.defaultdict(list);cut={}
    def may(ids,f):return all(I[x][1]&f for x in ids.split('+'))
    def pool(n,f):
        "the part of a pool that people with these services sell"
        keep={k:v for k,v in P[n].items() if may(k,f)}
        if not keep:return None
        if len(keep)==len(P[n]):used[n]=keep;return n
        k=(n,tuple(sorted(keep)));m=cut.setdefault(k,'%s_%d'%(n,1+sum(a[0]==n for a in cut)));used[m]=keep;return m
    kits={}
    for i,l in sorted(people.items()):
        e=z(OB[i].d()[b'EDID']).lower();f=services[l[0]]['flags'] if l and l[0] in services else 0
        if not f&0x37ff:continue
        trade,more=W.get(e) or W['*'];t=T[trade];where=side(i);core=[(k,n) for k,(_,n) in things(t['core'],1).items() if may(k,f)];picks=[]
        for w in t['picks']+more:
            n,c=w.split('*');c=int(c)
            if n not in P:raise SystemExit('stock.txt: there is no pool '+n)
            if n.endswith(('_west','_east')) and where!='mid':
                if not n.endswith(where):continue
                c=math.ceil(c*1.6)
            if p:=pool(n,f):picks.append((p,c))
        rare=trade in('general','fence') and not any(m.startswith('dunmer') for m in more)
        text="{core='%s',sets={%s},picks={%s}%s}"%(';'.join('%s,%d'%c for c in core),','.join("'%s'"%s for s in t['sets']),','.join("{'%s',%d}"%p for p in picks),",rare='%s'"%','.join(pool(n,f) for n in('dunmer_drinks','dunmer_goods','dunmer_weapons','dunmer_armor','dunmer_clothes') if pool(n,f)) if rare else '')
        k=kits.setdefault(text,len(kits)+1);out+=[(c,k) for c in l];q=random.Random(e)
        for lv in(1,10,25): # as merchants.lua does it
            have={c for c,_ in core}
            for s in t['sets']:
                a=[x for x in S[s] if x[0]<=lv+1]
                for x in {0,len(a)-1}|({len(a)//2} if len(a)>3 else set()):have|=set(a[x][1])
            for p,c in picks:
                a=[x for x,(l2,_) in used[p].items() if l2<=lv+1 and x not in have];have|=set(q.sample(a,min(c,len(a))))
            trial[trade,lv].append(len(have))
    with open(folder+'/stock.lua','w',encoding='utf8',newline='\n') as f:
        w=f.write;w('-- generated by tools/stock.py from data/stock.txt. pools and sets: level,things,how many;... "a+b" stands for both\nlocal S={pools={\n')
        for n,v in sorted(used.items()):w("%s='%s',\n"%(n,';'.join('%d,%s,%d'%(l,k,c) for k,(l,c) in sorted(v.items(),key=lambda x:(x[1][0],x[0])))))
        w('},\nsets={\n')
        for n,v in sorted(S.items()):w('%s={%s},\n'%(n,','.join("{%d,'%s'}"%(l,';'.join('%d,%s,%d'%(l,k,c) for k,(_,c) in sorted(t.items()))) for l,t in sorted(v,key=lambda x:x[0]))))
        w('},\nkits={\n');[w(t+',\n') for t in kits]
        w('},\nwho={\n');[w("['%s']=%d,\n"%x) for x in sorted(out)];w('}}\nreturn S\n')
    print('merchants',len(out),'kits',len(kits),'pools',{k:len(v) for k,v in sorted(used.items())})
    for t in T:
        if (t,1) in trial:print('  different goods at level 1, 10, 25: %-14s'%t,*('%d-%d'%(min(trial[t,l]),max(trial[t,l])) for l in(1,10,25)),'sellers',len(trial[t,1]))
    return I
