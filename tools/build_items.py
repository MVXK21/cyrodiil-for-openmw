"""Makes Oblivion's objects usable. OpenMW shows its chests, beds and loose items but does nothing with them, so every item gets a twin in Morrowind's
format, which scripts/cyrodiil/objects.lua hands out: with Oblivion's name, icon, value and model. What it looks like when worn, and how it protects,
comes from a Morrowind or Tamriel Data piece of the same material, because the bodies of the two games do not fit each other's clothes.
The people who stand for Oblivion's merchants and trainers get their originals' services, gold, spells and skills; what a shop has in stock is filled in
by scripts/cyrodiil/merchants.lua.
Writes work/items.bin (records, build_npcs.py puts them into CyrodiilNPCs.omwaddon), work/items.json (files to copy, keys and services of people) and
scripts/cyrodiil/objects_data.lua and map_data.lua. Record IDs are "CYO_" and Oblivion's editor ID, so they stay the same in later releases."""
import struct,re,collections,hashlib,json
import tes3,tes4,config,obnif,hidden,reach,locks,stock,owners
from tes4 import z
config.ready();R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R};_d={}
def d(i):
    if i not in _d:_d[i]=B[i].d()
    return _d[i]
edid=lambda i:z(d(i).get(b'EDID',b''));full=lambda i:z(d(i).get(b'FULL',b'')).strip();u32=lambda b,o=0:struct.unpack_from('<I',b,o)[0]
have={k for n in('Meshes','Textures - Compressed') for k in obnif.Bsa(config.need(config.OBLIVION,'Oblivion - %s.bsa'%n)).ix}
pick=lambda l,key:l[int(hashlib.sha1(key.encode()).hexdigest(),16)%len(l)] # always the same one for the same name
# --- pieces to look like
DON={'ARMO':[],'CLOT':[]}
for f in tes3.FILES[:4]:
    for t,s in tes3.load(f,('ARMO','CLOT')):
        g=dict(reversed(s));p=[(a,c) for a,c in s if a in('INDX','BNAM','CNAM')]
        if p or t=='ARMO' and struct.unpack_from('<I',g['AODT'])[0]==8:DON[t].append((tes3.z(g['NAME']),struct.unpack_from('<I',g['CTDT' if t=='CLOT' else 'AODT'])[0],p,g))
FAM=[('leather|bandit',['T_Imp_ColLeather_','netch_leather_']),('fur|marauder',['T_Imp_ColFur_','fur_']),('chain',['T_Imp_Chainmail_','imperial_chain_','chain']),('mithril',['T_Bre_Mithril_']),('dwarven',['dwemer_']),('orcish',['orcish_']),
 ('ebony',['ebony_']),('elven',['T_He_Direnni_']),('glass',['glass_']),('daedric|dremora',['daedric_']),('blades|akaviri',['T_Imp_Reman_']),('darkbrotherhood|shroud|mythicdawn|thief|grayfox',['DarkBrotherhood ']),
 ('legion|watch|palace|guard',['T_Imp_GuardTown1_','imperial ']),('arena|light',['T_Imp_StuddedLeather_','T_Imp_ColLeather_']),('steel|heavy|champion',['T_Com_Steel_','steel_']),('',['T_Com_Iron_','iron_','iron '])]
def armour(name,kind):
    "A donor of the right material for this slot, else the nearest there is."
    for pat,fams in[f for f in FAM if re.search(f[0],name,re.I)]+FAM[-2:]:
        for fam in fams:
            l=sorted((x for x in DON['ARMO'] if x[1]==kind and x[0].lower().startswith(fam.lower()) and re.search(r'(?i)(_0\d|helm|helmet|cuirass|greaves|boots|shield|armor|left|right|_[LR]|gauntlet|bracer)$',x[0])),key=lambda x:x[0].lower())
            if l:return pick(l,name)
CLASS=[('Upper|Unique|Emperor|Grand',['T_Imp_Et_','T_Imp_Ep_','T_Com_Et_','extravagant_','exquisite_']),('Middle|Greater',['T_Com_Ep_','T_Imp_Ep_','expensive_']),('',['T_Imp_Cm_','T_Com_Cm_','common_'])]
def clothing(name,kind):
    for pat,fams in[c for c in CLASS if re.search(c[0],name)]+CLASS[-1:]:
        l=sorted((x for x in DON['CLOT'] if x[1]==kind and any(x[0].startswith(f) for f in fams) and re.search(r'_0\d[a-e]?$',x[0]) and not re.search('Navy|Legion|Mananaut',x[0])),key=lambda x:x[0])
        if l:return pick(l,name)
# --- magic both games know
FX={'WABR':0,'WAWA':2,'SHLD':3,'FISH':4,'LISH':5,'FRSH':6,'BRDN':7,'FTHR':8,'OPEN':13,'FIDG':14,'SHDG':15,'FRDG':16,'DRAT':17,'DRHE':18,'DRSP':19,'DRFA':20,'DRSK':21,'DGAT':22,'DGHE':23,'DGSP':24,'DGFA':25,'DISK':26,'WKFI':28,'WKFR':29,'WKSH':30,
 'WKMA':31,'WKPO':35,'WKNW':36,'DIWE':37,'DIAR':38,'INVI':39,'CHML':40,'LGHT':41,'NEYE':43,'CHRM':44,'PARA':45,'SLNC':46,'CALM':49,'FRNZ':51,'DEMO':53,'RALY':55,'DSPL':57,'STRP':58,'TELE':59,'DTCT':64,'SABS':67,'REDG':68,'RFLC':68,'CUDI':69,'CUPO':72,'CUPA':73,
 'REAT':74,'REHE':75,'RESP':76,'REFA':77,'FOAT':79,'FOHE':80,'FOSP':81,'FOFA':82,'FOSK':83,'FOMM':84,'ABAT':85,'ABHE':86,'ABSP':87,'ABFA':88,'ABSK':89,'RSFI':90,'RSFR':91,'RSSH':92,'RSMA':93,'RSDI':94,'RSPO':97,'RSNW':98,'RSPA':99,'TURN':101,
 'ZSCA':102,'ZCLA':103,'ZDAE':104,'ZDRE':105,'ZGHO':106,'ZSKE':107,'ZSKA':107,'ZZOM':108,'ZWRA':110,'ZFIA':114,'ZFRA':115,'ZSTA':116,'COCR':118,'COHU':119,'BWDA':120,'BWSW':121,'BWMA':122,'BWAX':123,'BWBO':125,'BACU':127,'BAHE':128,'BABO':129,'BASH':130,'BAGA':131}
SKILL=dict(enumerate((1,8,5,0,4,26,3,16,11,13,10,12,14,15,20,21,23,24,18,19,25))) # Oblivion's skills in Morrowind's numbers
ATTR={17,22,74,79,85};SKL={21,26,78,83,89};lost=collections.Counter()
def effects(i):
    o=[]
    for a,b in tes4.subs(B[i].data()):
        if a==b'EFIT' and len(b)>=24:
            c=b[:4].decode('latin1');mag,area,dur,rng,av=struct.unpack_from('<IIIII',b,4);e=FX.get(c)
            if e is None:lost[c]+=1;continue
            at=av if e in ATTR and av<8 else -1;sk=SKILL.get(av-12,-1) if e in SKL else -1
            if (e in ATTR and at<0) or(e in SKL and sk<0):lost[c]+=1;continue
            o.append((e,sk,at,min(rng,2),area,max(1,min(dur,1440)),max(1,mag)))
    return o[:8]
ENAM=lambda l:[('ENAM',struct.pack('<hbbiiiii',e,sk,at,r,ar,du,mg,mg)) for e,sk,at,r,ar,du,mg in l]
recs=[];ench={};models=set();icons={};skipped=collections.Counter();left=[];TWIN={};
def enchant(x):
    if b'ENAM' not in x or u32(x[b'ENAM']) not in B:return None
    i=u32(x[b'ENAM'])
    if i not in ench:
        l=effects(i);ench[i]=None
        if l:
            t,charge,cost=struct.unpack_from('<III',d(i)[b'ENIT']);ench[i]='CYO_e_'+edid(i)
            t={0:0,1:2,2:1,3:3}[t];l=[(e,s,a,0 if t==3 else r,ar,du,mg) for e,s,a,r,ar,du,mg in l]
            recs.append(tes3.rec('ENCH',[('NAME',ench[i].encode()+b'\0'),('ENDT',struct.pack('<iiii',t,max(1,cost),max(1,charge),0))]+ENAM(l)))
    return ench[i]
def files(i):
    x=d(i);m=z(x.get(b'MOD2') or x.get(b'MODL',b'')).replace('/','\\');q=re.sub(r'\.\w+$','.dds',z(x.get(b'ICON',b'')).lower().replace('/','\\'));k='textures\\menus\\icons\\'+q
    if not m or 'meshes\\'+m.lower() not in have or not q or k not in have:return None
    models.add('meshes\\'+m.lower());icons['icons\\cyo\\'+q]=k;return m,'cyo\\'+q
SAME={'Gold001':['gold_001'],'Lockpick':['pick_apprentice_01'],'RepairHammer':['hammer_repair']} # Morrowind has a use for these
def weapontype(e,t):
    if t==5:return 9
    if t==4:return 5
    if re.search('dagger|shortsword|tanto|knife',e,re.I):return 0
    if re.search('battleaxe',e,re.I):return 8
    if re.search('axe',e,re.I):return 7 if t==2 else 8
    return {0:1,1:2,2:3,3:4}[t]
# type -> (speed, damage against Oblivion's, then the shares of chop, slash and thrust)
WT={0:(2.,1.1,1,1,1),1:(1.35,1.45,.9,1,.3),2:(1.25,1.9,1,.85,.35),3:(1.3,1.35,1,.35,.35),4:(1.,2.,1,.7,.2),5:(1.5,1.,.7,.7,.5),7:(1.25,1.7,1,.3,.1),8:(1.,2.6,1,.75,.1),9:(1.,2.6,1,0,0),12:(1.,.55,1,0,0)}
def twin(i):
    "The Morrowind-format records that stand for an Oblivion item: a list of IDs, usually one; gloves are two. Empty if there is none."
    if i in TWIN:return TWIN[i]
    r=B[i];t=r.type;e=edid(i);x=d(i);TWIN[i]=[]
    if e in SAME:TWIN[i]=SAME[e];return TWIN[i]
    if t=='LIGH':
        if re.match('Torch',e):TWIN[i]=['torch']
        return TWIN[i]
    n=full(i);f=files(i) if n and n!='Planter' else None
    if not f or re.match('(?i)test',e):skipped[t]+=1;left.append(t+' '+e);return []
    m,ic=f;I=ic.encode('cp1252')+b'\0';en=enchant(x) if t in('BOOK','WEAP','ARMO','CLOT','AMMO') else None;E=[('ENAM',en.encode()+b'\0')] if en else []
    def rec(kind,data,suffix='',after=(),icon='ITEX'):
        id_='CYO_'+e+suffix
        if t=='KEYM' and len(id_)>32:id_='CYO_key_%06x'%i # people carry keys, and there an ID has room for 32 letters
        recs.append(tes3.rec(kind,[('NAME',id_.encode()+b'\0'),('MODL',m.encode('cp1252')+b'\0'),('FNAM',n.encode('cp1252')+b'\0')]+data+[(icon,I)]+list(after)));TWIN[i].append(id_.lower())
    if t in('MISC','SLGM','KEYM'):v,w=struct.unpack_from('<if',x[b'DATA']);rec('MISC',[('MCDT',struct.pack('<fii',w,v,int(t=='KEYM')))])
    elif t=='INGR':
        l=effects(i)[:4];p=lambda k,q:struct.pack('<4i',*([k(a) for a in l]+[q]*(4-len(l))))
        rec('INGR',[('IRDT',struct.pack('<fi',struct.unpack('<f',x[b'DATA'])[0],u32(x[b'ENIT']))+p(lambda a:a[0],-1)+p(lambda a:a[1],-1)+p(lambda a:a[2],-1))])
    elif t=='ALCH':
        id_='CYO_'+e;TWIN[i]=[id_.lower()];recs.append(tes3.rec('ALCH',[('NAME',id_.encode()+b'\0'),('MODL',m.encode('cp1252')+b'\0'),('TEXT',I),('FNAM',n.encode('cp1252')+b'\0'),
         ('ALDT',struct.pack('<fii',struct.unpack('<f',x[b'DATA'])[0],u32(x[b'ENIT']),0))]+ENAM([(a,b,c,0,0,du,mg) for a,b,c,_,_,du,mg in effects(i)])))
    elif t=='APPA':
        k,v,w,q=struct.unpack_from('<BIff',x[b'DATA']);rec('APPA',[('AADT',struct.pack('<iffi',k,max(.5,q/50),w,v))])
    elif t=='BOOK':
        fl,sk,v,w=struct.unpack_from('<Bbif',x[b'DATA']);text=re.sub(rb'(?i)<img[^>]*>|</?font[^>]*>|</?p[^>]*>',b'',x.get(b'DESC',b'').rstrip(b'\0'))
        rec('BOOK',[('BKDT',struct.pack('<fiiii',w,v,int(bool(fl&1) or bool(en)),SKILL.get(sk,-1),0))],after=[('TEXT',b'<DIV ALIGN="LEFT"><FONT COLOR="000000" SIZE="3" FACE="Magic Cards"><BR>\r\n'+text+b'<BR>\r\n')]+E)
    elif t=='AMMO':
        _,_,v,w,dm=struct.unpack_from('<fIIfH',x[b'DATA']);b=max(1,round(dm*WT[12][1]))
        rec('WEAP',[('WPDT',struct.pack('<fihHffH6Bi',w,v,12,0,1,1,0,max(1,b//2),b,0,0,0,0,0))],after=E)
    elif t=='WEAP':
        k,_,reach,_,v,h,w,dm=struct.unpack_from('<IffIIIfH',x[b'DATA']);k=weapontype(e,k);sp,mul,*sh=WT[k];P=[]
        for s in sh:b=min(255,round(dm*mul*s));P+=[max(1,round(b*.2)) if b else 0,b]
        silver=2 if re.search('silver',e,re.I) else 1 if en or re.search('daedric|glass|ebony',e,re.I) else 0
        rec('WEAP',[('WPDT',struct.pack('<fihHffH6Bi',w,min(v,2**31-1),k,min(65535,max(1,h*8)),sp,max(.8,min(1.5,reach)),100,*P,silver))],after=E)
    else: # ARMO, CLOT
        bits=struct.unpack_from('<H',x[b'BMDT'])[0]
        if t=='ARMO':_,v,_,w=struct.unpack_from('<HIIf',x[b'DATA'])
        else:v,w=struct.unpack_from('<if',x[b'DATA'])
        def worn(kind,slot,suffix='',share=1):
            a=armour(e,slot) if kind=='ARMO' else clothing(e,slot) if slot not in(8,9) else ('',slot,[],None)
            if not a:return
            if kind=='ARMO':
                _,dw,_,dh,de,da=struct.unpack_from('<Ifiiii',a[3]['AODT'])
                if t=='CLOT':dw,da=w,0
                rec('ARMO',[('AODT',struct.pack('<Ifiiii',slot,dw,v//share,dh,de,da))],suffix,a[2]+E)
            else:rec('CLOT',[('CTDT',struct.pack('<IfHH',slot,w/share,min(v//share,65535),60 if slot in(8,9) else 30))],suffix,a[2]+E)
        def hands():
            L,Q=(6,7) if t=='ARMO' else (6,5)
            if t=='ARMO' and not armourexact(e,6):L,Q=9,10
            worn(t,L,'_L',2);worn(t,Q,'_R',2)
        if bits&0x2000:worn('ARMO',8)
        elif bits&0x4 and bits&0x8:worn('CLOT',4) if t=='CLOT' else worn('ARMO',1)
        elif bits&0x4:worn(t,1 if t=='ARMO' else 2)
        elif bits&0x8:worn(t,4 if t=='ARMO' else 0)
        elif bits&0x20:worn(t,5 if t=='ARMO' else 1)
        elif bits&0x10:hands()
        elif bits&0x3:worn('ARMO',0)
        elif bits&0xC0:worn('CLOT',8)
        elif bits&0x100:worn('CLOT',9)
        if not TWIN[i]:skipped[t+' nothing to look like']+=1
    return TWIN[i]
def armourexact(name,kind): # does the first family that fits have gauntlets, or only bracers?
    fams=next(f[1] for f in FAM if re.search(f[0],name,re.I));return any(x[1]==kind and x[0].lower().startswith(f.lower()) for x in DON['ARMO'] for f in fams)
ITEMS=('MISC','SLGM','KEYM','INGR','ALCH','APPA','BOOK','AMMO','WEAP','ARMO','CLOT','LIGH')
for r in R:
    if r.type in ITEMS:twin(r.id)
q=lambda s:"'%s'"%s;ids=lambda i:'+'.join(TWIN.get(i,())) # 'a+b' stands for both
# --- loot lists and containers
LIST={}
def entry(i):
    if i not in B:return ''
    if B[i].type!='LVLI':return ids(i)
    k='*%06x'%i
    if k not in LIST:
        LIST[k]=None;x=d(i);l=[]
        for a,b in tes4.subs(B[i].data()):
            if a==b'LVLO':lv,f=struct.unpack_from('<h2xI',b);l.append((lv,entry(f),max(1,struct.unpack_from('<h',b,8)[0]) if len(b)>=10 else 1)) # '' keeps the odds
        LIST[k]=(x.get(b'LVLD',b'\0')[0],x.get(b'LVLF',b'\0')[0],l)
    return k
BOX={};names={}
for r in R:
    if r.type=='CONT':
        n=full(r.id) or 'Container';names[n]='cyo_box_'+re.sub(r'\W+','_',n).lower();BOX[r.id]=(names[n],[(entry(u32(b)),struct.unpack_from('<i',b,4)[0]) for a,b in tes4.subs(B[r.id].data()) if a==b'CNTO'],d(r.id)[b'DATA'][0]>>1&1)
for n,i in sorted(names.items()):
    recs.append(tes3.rec('CONT',[('NAME',i.encode()+b'\0'),('MODL',b'o\\contain_crate_01.nif\0'),('FNAM',n.encode('cp1252')+b'\0'),('CNDT',struct.pack('<f',100000)),('FLAG',struct.pack('<I',8))]))
assert len(set(names.values()))==len(names)
BED=[r.id for r in R if r.type=='FURN' and re.search(r'(?i)\bbed(roll)?\b',full(r.id)) or r.type=='FURN' and re.search('(?i)bed(0|roll|crawl)',edid(r.id))]
FLORA={r.id:(ids(u32(d(r.id)[b'PFIG'])),round(sum(d(r.id).get(b'PFPC',b'\x32'*4)[:4])/4)) for r in R if r.type=='FLOR' and b'PFIG' in d(r.id) and u32(d(r.id)[b'PFIG']) in B}
# --- owners: Oblivion's person, or the people of that organisation who live here with us
O=tes4.load();OB={r.id:r for r in O};cast=[l.split('|')[0] for l in open(config.DATA+'/numbers/cast.txt',encoding='utf8').read().splitlines()]
people=collections.defaultdict(list);npc={z(r.d()[b'EDID']):r for r in O if r.type=='NPC_'};member=collections.defaultdict(list);keys=collections.defaultdict(list)
for c in cast:
    e=c[4:];e=e if e in npc else re.sub(r'_[0-9a-f]{6}$','',e)
    if e not in npc:continue
    people[npc[e].id].append(c.lower())
    for a,b in tes4.subs(npc[e].data()):
        if a==b'SNAM':member[u32(b)].append(c.lower())
        if a==b'CNTO' and u32(b) in B and B[u32(b)].type=='KEYM' and ids(u32(b)):keys[c].append(TWIN[u32(b)][0])
# --- services. The bits mean the same in both games, except that Oblivion has no word for lockpicks and hammers (they are "misc") and Morrowind none for
# recharging, whose nearest relative is enchanting
SELL=0x3dff;KEEP=0x3dff|0x4000|0x20000;SERV={};SHOP={};SPELL={}
BASE={i:struct.unpack_from('<f',dict(s)['MEDT'],4)[0] for f in tes3.FILES[:1] for t,s in tes3.load(f,('MGEF',)) for i in [struct.unpack('<i',dict(s)['INDX'])[0]]}
NODUR={12,13,57,60,61,62,63,69,70,71,72,73,133} # effects without a duration
NOMAG={0}|{2}|{39}|{45,46}|{58}|set(range(60,64))|set(range(69,74))|set(range(102,117))|set(range(120,135))|set(range(136,143)) # and without a magnitude, as OpenMW has them
def cost(l): # as Morrowind works it out, so that Oblivion's spells are as hard to cast and as dear as its own
    c=0
    for e,_,_,rng,area,dur,mag in l:c+=(max(1,1 if e in NOMAG else mag)*.1*BASE[e]*(1 if e in NODUR else dur)+.05*area*BASE[e])*.5*(1.5 if rng==2 else 1)
    return max(1,round(c))
def spell(i):
    "The Morrowind-format record of an Oblivion spell, or None if Morrowind lacks one of its effects."
    if i in SPELL:return SPELL[i]
    SPELL[i]=None;b=OB.get(i)
    if not b or b.type!='SPEL':return None
    x=b.d();B.setdefault(i,b);n=sum(a==b'EFID' for a,_ in tes4.subs(b.data()));l=effects(i);name=z(x.get(b'FULL',b'')).strip()
    if u32(x[b'SPIT']) or not name or not l or len(l)!=n:return None
    id_='CYO_'+z(x[b'EDID']);id_=id_ if len(id_)<32 else 'CYO_s_%06x'%i;SPELL[i]=id_
    recs.append(tes3.rec('SPEL',[('NAME',id_.encode()+b'\0'),('FNAM',name.encode('cp1252')+b'\0'),('SPDT',struct.pack('<iii',0,cost(l),0))]+ENAM(l)));return id_
def kinds(b):return {'WEAP':1,'AMMO':1,'ARMO':2,'CLOT':4,'BOOK':8,'INGR':0x10,'LIGH':0x80,'APPA':0x100,'MISC':0x400,'SLGM':0x400,'ALCH':0x2000}.get(b.type,0)
chests=[] # (cell, services, content) of every merchant who has a shop chest
who={u32(r.d()[b'NAME']):r for r in O if r.type=='ACHR' and not r.flags&0x20}
for r in O:
    if r.type=='ACHR' and b'XMRC' in (x:=r.d()) and u32(x[b'NAME']) in people:
        c=OB.get(u32(x[b'XMRC']));v=OB[u32(x[b'NAME'])].d().get(b'AIDT',b'');k=u32(OB[c.id].d()[b'NAME']) if c else 0
        if k in BOX:chests.append((r.cell,u32(v,4),k,u32(x[b'NAME'])))
nostock=[]
for i,ids_ in sorted(people.items()):
    x=OB[i].d();v=u32(x[b'AIDT'],4)
    if not v&(KEEP|0x800|0x10000):continue
    teach,most=struct.unpack_from('<bB',x[b'AIDT'],8);gold,level=struct.unpack_from('<Hh',x[b'ACBS'],8);magicka,tired=struct.unpack_from('<HH',x[b'ACBS'],4)
    sp=sorted({k for a,b in tes4.subs(OB[i].data()) if a==b'SPLO' and (k:=spell(u32(b)))}) if v&0x800 else []
    f=v&KEEP|(0x660 if v&0x400 else 0)|(0x10000 if v&0x10000 else 0)|(0x800 if sp else 0)
    if not most or teach not in SKILL:f&=~0x4000
    if v&SELL&~0x800:
        # An assistant without a chest sells what the shop has; without a shop, what others of the trade have
        own=[c for c in chests if c[3]==i] or [c for c in chests if i in who and c[0]==who[i].cell and c[1]&v&SELL];own=own or sorted(chests,key=lambda c:(-bin(c[1]&v&SELL).count('1'),bin((c[1]^v)&SELL).count('1'),c[2]))[:1]
        SHOP[i]=BOX[own[0][2]][1]+[(e,n) for a,b in tes4.subs(OB[i].data()) if a==b'CNTO' and u32(b) in B and kinds(B[u32(b)])&v&~7 for e,n in [(entry(u32(b)),struct.unpack_from('<i',b,4)[0])]]
        if not any(e for e,_ in SHOP[i]):nostock.append(edid(i) if i in B else z(x[b'EDID']))
    D=x[b'DATA'];skills=[0]*27
    for a,b in SKILL.items():skills[b]=min(100,D[a])
    if f&0x4000: # Morrowind's trainers offer their three best skills: Oblivion's one comes first, the others stay well behind
        skills=[min(q,most//2) for q in skills];skills[SKILL[teach]]=most
    SERV_=dict(flags=f,gold=gold,level=level if not u32(x[b'ACBS'])&0x80 and level>0 else 0,attributes=[max(1,min(100,q)) for q in D[25:33]],skills=skills,health=max(30,min(1000,u32(D,21))),magicka=min(1000,magicka+2*D[26]),fatigue=max(50,min(1000,tired)),spells=sp)
    for c in ids_:SERV[c]=SERV_
SETS={}
def owner(x):
    if b'XOWN' not in x:return None
    i=u32(x[b'XOWN']);l=people.get(i) or member.get(i)
    if not l:return None
    k=','.join(l[:12]);return SETS.setdefault(k,len(SETS)+1)
W={r.id for r in R if r.type=='WRLD'};NOTSHOWN=('CLOT','APPA','SLGM','KEYM') # kinds OpenMW does not show at all: the script places the twins
# How many doors each place is away from the open country. A lock counts only on the way in: Oblivion locks some doors from the inside, where its people
# would open them, and nobody may be trapped.
node=lambda r:r.world or r.cell;away={0x3c:0};todo=collections.deque(away);link=collections.defaultdict(set);tele={}
for r in R:
    if r.type=='REFR' and b'XTEL' in (x:=r.d()) and (t:=B.get(u32(x[b'XTEL']))):link[node(r)].add(node(t));tele[r.id]=node(r),node(t)
while todo:
    a=todo.popleft()
    for b in sorted(link[a]):
        if b not in away:away[b]=away[a]+1;todo.append(b)
outward=lambda i:i in tele and away.get(tele[i][1],99)<away.get(tele[i][0],99);freed=0
cellown={};refown={};LOCK={};DROP=collections.defaultdict(list);REF={r.id:r for r in R if r.type=='REFR'};count=collections.Counter()
owners.known(cast);marks={};ANY=next(r.id for r in R if r.type=='FACT') # the mark only says "somebody's"; who that is, the script knows
for r in R:
    if r.type=='CELL' and r.world is None:
        o=owner(r.d())
        if not o and (l:=owners.room(full(r.id))):k=','.join(l);o=SETS.setdefault(k,len(SETS)+1);print('owner for',full(r.id),l[0])
        if o:cellown[r.id]=o
for r in REF.values():
    x=r.d();b=B.get(u32(x[b'NAME']))
    if not b:continue
    o=owner(x);inside=r.world is None
    if b.type in ITEMS or b.type in('CONT','FURN','FLOR'):
        if o is None and not inside:o=owner(d(r.cell)) if r.cell in B else None
        if o:refown[r.id]=o
        mine=bool(o or inside and r.cell in cellown) and(b.type!='FURN' or b.id in BED) # nobody minds who sits on a chair
        if mine and b'XOWN' not in x:marks[r.id]=u32(d(r.cell).get(b'XOWN',struct.pack('<I',ANY))) if inside else ANY
        if not mine and b'XOWN' in x:marks[r.id]=0
    if b.type in NOTSHOWN and ids(b.id):
        p=struct.unpack('<6f',x[b'DATA']);s=struct.unpack('<f',x[b'XSCL'])[0] if b'XSCL' in x else 1;k='%06x'%r.cell if inside else '%06x:%d:%d'%(r.world,p[0]//4096,p[1]//4096);n=u32(x[b'XCNT']) if b'XCNT' in x else 1
        DROP[k].append('%s,%s,%.1f,%.1f,%.1f,%.3f,%.3f,%.3f,%.2f,%d,%d'%('%06x'%r.id,TWIN[b.id][0] if len(TWIN[b.id])==1 else ids(b.id),*p,s,n,o or cellown.get(r.cell,0)));count[b.type]+=1
    if b'XLOC' in x and b.type in('DOOR','CONT') and (x[b'XLOC'][0] or u32(x[b'XLOC'],4)):
        if outward(r.id):freed+=1;continue
        l,k=x[b'XLOC'][0],u32(x[b'XLOC'],4);two=u32(x[b'XTEL']) if b'XTEL' in x else 0;LOCK[r.id]=(max(1,min(100,l)),ids(k) if k in B else '',two)
# Doors that lead nowhere and cannot swing: shams, pieces of a long ladder, trap doors above one. OpenMW would make them vanish for five seconds. They pass the player on
# to the real door they belong to, if there is one, else they say that they do not open.
STILL={i:(','.join('%06x'%k for k in l),int(c)) for i,(l,c) in reach.shams(REF.values(),B,obnif.Bsa().get).items()}
locks.ease(LOCK,STILL,REF)
print('doors that neither lead nor swing',len(STILL),'of these belong to a real one',sum(bool(v[0]) for v in STILL.values()))
# Display cases: a second one of each kind, with its lid up, takes the place of a case that is opened (cases.py makes the models)
CASE={}
for i in sorted({u32(r.d()[b'NAME']) for r in REF.values() if u32(r.d()[b'NAME']) in B}):
    if B[i].type=='DOOR' and 'displaycase' in (m:=z(d(i).get(b'MODL',b'')).lower().replace('/','\\')):
        n='cyrodiil\\'+m.split('\\')[-1].replace('.nif','_open.nif');CASE[i]=('CYA_open_'+edid(i),n,m);recs.append(tes3.rec('ACTI',[('NAME',CASE[i][0].encode()+b'\0'),('MODL',n.encode()+b'\0'),('FNAM',(full(i) or 'Display Case').encode('cp1252')+b'\0')]))
print('kinds of display cases',len(CASE))
# The portcullises of the Arena sink into the ground when they are opened, and stay there: how far
GATES={}
for i in sorted({u32(r.d()[b'NAME']) for r in REF.values() if u32(r.d()[b'NAME']) in B}):
    if B[i].type=='DOOR' and (m:=z(d(i).get(b'MODL',b'')).lower().replace('/','\\')).endswith('chorrolarenainteriorirongate02.nif'):
        h=[v[2] for P,_ in obnif.tris(obnif.Bsa().get(m))[0] for v in P];GATES[i]=round(max(h)-min(h))+20
if len(GATES)!=2:raise SystemExit('the gates of the Arena are not where they were')
with open(config.BUILD+'/scripts/cyrodiil/objects_data.lua','w',encoding='utf8',newline='\n') as f:
    w=f.write;w('-- generated by tools/build_items.py. Numbers are the last six digits of Oblivion form IDs.\nlocal D={}\n')
    def table(n,l,form): # Lua allows only so many values in one constructor, so big tables come in pieces
        w('D.%s={}\n'%n)
        for a in range(0,len(l),3000):w('do local t=D.%s;for k,v in pairs({\n%s}) do t[k]=v end end\n'%(n,''.join(form(*e) for e in l[a:a+3000])))
    table('items',sorted((i,ids(i)) for i in TWIN if TWIN[i] and B[i].type not in NOTSHOWN and B[i].type!='LIGH'),lambda i,v:"['%06x']='%s',\n"%(i,v))
    table('boxes',sorted(BOX.items()),lambda i,v:"['%06x']={'%s',{%s}%s},\n"%(i,v[0],','.join("{'%s',%d}"%(a,c) for a,c in v[1] if a),',1' if v[2] else '')) # 1: refills
    table('lists',sorted(LIST.items()),lambda k,v:"['%s']={%d,%d,{%s}},\n"%(k,v[0],v[1],','.join("{%d,'%s',%d}"%e for e in v[2])))
    table('beds',[(i,) for i in sorted(BED)],lambda i:"['%06x']=true,\n"%i)
    table('flora',sorted(FLORA.items()),lambda i,v:"['%06x']={'%s',%d},\n"%(i,*v) if v[0] else '')
    table('locks',sorted(LOCK.items()),lambda i,v:"['%06x']={%d,'%s','%06x'},\n"%(i,*v))
    table('still',sorted(STILL.items()),lambda i,v:"['%06x']={'%s'%s},\n"%(i,v[0],',true' if v[1] else '')) # true: a ladder or trap door
    table('cases',sorted(CASE.items()),lambda i,v:"['%06x']='%s',\n"%(i,v[0].lower()))
    table('gates',sorted(GATES.items()),lambda i,v:"['%06x']=%d,\n"%(i,v))
    table('owners',sorted((v,k) for k,v in SETS.items()),lambda v,k:"[%d]={%s},\n"%(v,','.join(map(q,k.split(',')))))
    table('cellowner',sorted(cellown.items()),lambda i,v:"['%06x']=%d,\n"%(i,v))
    table('refowner',sorted(refown.items()),lambda i,v:"['%06x']=%d,\n"%(i,v))
    table('drops',sorted(DROP.items()),lambda k,v:"['%s']='%s',\n"%(k,';'.join(v)))
    w('return D\n')
# --- the paper map: Oblivion's picture and signs, and where on it things are
TAM=B[0x3c].d();mw,mh,mx0,my0,mx1,my1=struct.unpack('<iihhhh',TAM[b'MNAM']);W_={r.id:r for r in R if r.type=='WRLD'};city=collections.defaultdict(list);MARK=[]
child=sorted(i for i,r in W_.items() if u32(r.d().get(b'WNAM',b'\0'*4))==0x3c) # city worlds: they lie where the city lies
SIGN={1:'camp',2:'cave',3:'city',4:'elven_ruin',5:'fort_ruin',6:'mine',7:'mountain_peak',8:'tavern',9:'settlement',10:'daedric_shrine'}
for r in R:
    if r.type=='REFR' and b'XMRK' in (x:=r.d()):
        n=z(x.get(b'FULL',b''));k=x[b'TNAM'][0];p=struct.unpack_from('<2f',x[b'DATA'])
        if r.world in child:city[re.sub('^City of |,.*','',z(W_[r.world].d()[b'FULL']))].append(p)
        elif k in SIGN and n and n!='A Strange Door':MARK.append(('%06x'%r.id,n,SIGN[k],round(p[0]),round(p[1]),int(k==3)))
for n,l in sorted(city.items()):MARK.append((n,n,'city',round(sum(p[0] for p in l)/len(l)),round(sum(p[1] for p in l)/len(l)),1))
MAPDIR='textures\\menus\\map\\world\\'
for n in['cyrodiil_resized','world_map_marker_you_are_here']+['world_map_icon_'+k for k in SIGN.values()]:
    if MAPDIR+n+'.dds' not in have:raise SystemExit('no map picture '+n)
    icons[MAPDIR+n+'.dds']=MAPDIR+n+'.dds'
with open(config.BUILD+'/scripts/cyrodiil/map_data.lua','w',encoding='utf8',newline='\n') as f:
    f.write('-- generated by tools/build_items.py: the part of the picture in use, the cells at its corners, the worlds that share its coordinates, and the places\n')
    f.write('return{width=%d,height=%d,left=%d,top=%d,right=%d,bottom=%d,worlds={%s},\nplaces={\n%s}}\n'%(mw,mh,mx0*4096,my0*4096,mx1*4096,my1*4096,','.join("['%06x']=true"%i for i in[0x3c]+child),
     ''.join('{id=%s,name=%s,sign=%s,x=%d,y=%d,known=%s},\n'%(json.dumps(a,ensure_ascii=False),json.dumps(n,ensure_ascii=False),q(k),x,y,'true' if v else 'false') for a,n,k,x,y,v in sorted(MARK))))
owners.write(marks);print('marked as owned',sum(bool(v) for v in marks.values()),'marks taken off',sum(not v for v in marks.values()))
stock.make(OB,LIST,entry,{i:l for i,l in people.items() if i in SHOP},SERV,recs,config.BUILD+'/scripts/cyrodiil')
open(config.WORK+'/items.bin','wb').write(b''.join(recs))
heldin={k for b in BOX.values() for k,_ in b[1]}|{e for l in LIST.values() for _,e,_ in l[2]}
json.dump({'records':len(recs),'models':sorted(models),'icons':icons,'keys':{k:sorted(set(v)) for k,v in sorted(keys.items())},'services':SERV,'cases':{'meshes\\'+n:'meshes\\'+m for _,n,m in CASE.values()}},open(config.WORK+'/items.json','w'),indent=0,sort_keys=True)
print('records',len(recs),collections.Counter(r[:4].decode() for r in recs));print('Oblivion items with a twin',sum(bool(v) for v in TWIN.values()),'without',dict(skipped),'effects unknown to Morrowind',dict(lost))
print('containers',len(BOX),'lists',len(LIST),'beds',len(BED),'plants',len(FLORA),'locks',len(LOCK),'left out because they lead outwards',freed,'keys carried by',len(keys),'people; keys nobody has',len({v[1] for v in LOCK.values() if v[1]}-{x for v in keys.values() for x in v}-heldin))
print('owners',len(SETS),'cells',len(cellown),'objects',len(refown),'placed by the script',dict(count),'models',len(models),'icons',len(icons))
print('services for',len(SERV),'people: goods',len(SHOP),'spells',sum(bool(v['spells']) for v in SERV.values()),'training',sum(bool(v['flags']&0x4000) for v in SERV.values()),'repairs',sum(bool(v['flags']&0x20000) for v in SERV.values()),'enchanting',sum(bool(v['flags']&0x10000) for v in SERV.values()),'nothing in stock',nostock)
print('spells',sum(bool(v) for v in SPELL.values()),'without a counterpart',[z(OB[i].d().get(b'FULL',b'')) for i,v in SPELL.items() if not v and i in OB and OB[i].type=='SPEL'],'places on the map',len(MARK))
print('left out',[x for x in left if not re.search(r'(?i) (SE|test|XP|Dremora)',x)])
