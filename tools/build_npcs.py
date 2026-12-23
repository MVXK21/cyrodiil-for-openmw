"""CyrodiilNPCs.omwaddon (new NPCs mixed from Project Cyrodiil records) + scripts/cyrodiil/spawns.lua, for all of Cyrodiil."""
import struct,random,re,collections,math
import tes3,tes4,config
config.ready()
from tes4 import z
import json,hidden
rnd=random.Random(7);TAM=0x3c
R=tes4.load();B={r.id:r for r in R};cells={r.id:r for r in R if r.type=='CELL'}
rname={r.id:z(r.d()[b'EDID']) for r in R if r.type=='RACE'}
# --- donors
pc=[];known=set()
for t,s in tes3.load(tes3.FILES[4],('NPC_',)):
    g=dict(reversed(s));i=tes3.z(g['NAME']);nm=tes3.z(g.get('FNAM',b''));race=tes3.z(g['RNAM']);fl=struct.unpack('<I',g['FLAG'])[0]
    cl=tes3.z(g['CNAM']);n=sum(1 for a,_ in s if a=='NPCO')
    if len(g['NPDT'])<12 or not nm or n<2 or 'BNAM' not in g:continue
    pc.append(dict(id=i,name=nm,race=race,sex=fl&1,cls=cl,s=s,g=g,fac=tes3.z(g.get('ANAM',b'')),guard='Guard_' in i))
good=[p for p in pc if not p['guard'] and not re.search(r'_D_|pirate|bandit|smuggl|dead|prison|slave|navy|necro|ghost',p['id']+p['cls'],re.I) and struct.unpack_from('<HB',p['g']['AIDT'])[0]>=0 and p['g']['AIDT'][2]<=30]
def grpof(r):
    if r.startswith('T_Els') or r=='Khajiit':return 'Khajiit'
    return r
by=collections.defaultdict(list)
for p in good:by[grpof(p['race']),p['sex']].append(p)
foes=[p for p in pc if not p['guard'] and re.search(r'_D_|pirate|bandit|smuggl|necro',p['id']+p['cls'],re.I)]
MAGE=re.compile('mage|sorc|witch|necro|warlock|heal|priest|conj|battle',re.I)
print('foes',len(foes),'mages',sum(bool(MAGE.search(p['cls'])) for p in foes+good));print('donors',{k:len(v) for k,v in by.items() if len(v)>3})
RM={'HighElf':'High Elf','DarkElf':'Dark Elf','WoodElf':'Wood Elf'}
used=set(p['name'] for p in pc);recs=[];gen=[]
SKIP={'SCRI','NAME','FNAM','ANAM','NPCS','AI_W','AI_T','AI_F','AI_E','AI_A','CNDT','DODT','DNAM','XSCL','NPCO','AIDT','FLAG','CNAM','NPDT','DELE'}
def make(race,sex,wander):
    pool=by.get((race,sex)) or by['Imperial',sex];a=rnd.choice(pool)
    # outfit donor: same sex; beasts only from beasts (boots/helmets don't fit)
    beast=race in('Argonian','Khajiit')
    b=rnd.choice(pool if beast else [p for p in good if p['sex']==sex and grpof(p['race']) not in('Argonian','Khajiit') and p['cls'] not in('Noble',)])
    same=[p for p in pool if p['race']==a['race']] or pool
    for _ in range(60):
        f=rnd.choice(same)['name'].split();l=rnd.choice(same)['name'].split();nm=f[0]+(' '+l[-1] if len(l)>1 else '')
        if nm not in used:break
    used.add(nm);i='CYP_npc_%04d'%len(recs);g=a['g']
    ai=bytearray(b['g']['AIDT']);ai[2]=30;ai[8:12]=bytes(4) # no services
    s=[('NAME',i.encode()+b'\0'),('MODL',g['MODL']) if 'MODL' in g else None,('FNAM',nm.encode('cp1252')+b'\0'),('RNAM',g['RNAM']),('CNAM',b['g']['CNAM']),('ANAM',b'\0'),('BNAM',g['BNAM']),('KNAM',g['KNAM']),('NPDT',b['g']['NPDT']),('FLAG',g['FLAG'])]
    s=[x for x in s if x]+[('NPCO',c) for t,c in b['s'] if t=='NPCO' and not re.match(rb'(?i).{4}(pc_|.*key|.*note)',c)]
    s+=[('AIDT',bytes(ai)),('AI_W',struct.pack('<hhB8sB',wander,5,0,bytes([60,20,10,0,0,0,0,0]),1))]
    recs.append(tes3.rec('NPC_',s));return i
def hostile(role):
    """A shared pool per role: bandit/marauder fighters, mage types, vampires."""
    pool=HP.setdefault(role,[])
    if len(pool)<HN[role] :
        mage=role in('necromancer','conjurer')
        src=[p for p in foes+good if bool(MAGE.search(p['cls']))==mage and (mage or p in foes or re.search('warrior|rogue|archer|knight|barbarian|scout',p['cls'],re.I))]
        b=rnd.choice(src);a=rnd.choice([p for p in by[grpof(b['race']),b['sex']] or [b] if p['race']==b['race']] or [b]);g=a['g'];ai=bytearray(b['g']['AIDT']);ai[2]=90;ai[8:12]=bytes(4)
        i='CYP_%s_%02d'%(role,len(pool));l=[('NAME',i.encode()+b'\0')]+([('MODL',g['MODL'])] if 'MODL' in g else [])
        l+=[('FNAM',role.capitalize().encode()+b'\0'),('RNAM',g['RNAM']),('CNAM',b['g']['CNAM']),('ANAM',b'\0'),('BNAM',g['BNAM']),('KNAM',g['KNAM']),('NPDT',b['g']['NPDT']),('FLAG',g['FLAG'])]
        l+=[(t,c) for t,c in b['s'] if t=='NPCO' and not re.match(rb'(?i).{4}(pc_|.*key|.*note)',c)]+[(t,c) for t,c in b['s'] if t=='NPCS']
        l+=[('AIDT',bytes(ai)),('AI_W',struct.pack('<hhB8sB',256,5,0,bytes([60,20,10,0,0,0,0,0]),1))]
        recs.append(tes3.rec('NPC_',l));pool.append(i);return i
    return rnd.choice(pool)
HP={};HN={'bandit':40,'marauder':30,'necromancer':25,'conjurer':25,'vampire':20,'cultist':15}
guards=[p['id'] for p in pc if re.match(r'PC_m1_Guard_(SC|Gst|Cha)_[MF][SW]$',p['id'])]
known={}
for f in tes3.FILES:
    for t,x in tes3.load(f,('CREA',)):
        i=tes3.z(dict(reversed(x))['NAME']);known[i.lower()]=i
def C(*l):
    o=[]
    for e in l:
        e=e if e.startswith('T_') or e in('scamp','clannfear','atronach_flame','atronach_frost') else 'T_'+e
        if e.lower() not in known:raise SystemExit('unknown creature '+e)
        o.append(known[e.lower()])
    return o
Y='Cyr_Fau_';G='Glb_Fau_'
AMB={'gold':C(Y+'Moonc_01',Y+'Goat_01',Y+'BirdStridN_01',Y+'Butterfly_01',Y+'Butterfly_02',G+'Deer_01',Y+'Donk_01'),
 'niben':C(Y+'BirdAebis_01',Y+'Butterfly_03',Y+'Moth_01',Y+'FrogBul_01',Y+'Muskrat_01',G+'Deer_01',Y+'SnkDmAspis_01'),
 'black':C(Y+'BirdAebis_01',Y+'BirdStridN_01',Y+'Butterfly_01',Y+'FrogBul_01',G+'Deer_01',Y+'Moonc_01',Y+'RvNewt_01',Y+'SnkDmAspis_01'),
 'heart':C(G+'Deer_01',G+'Squirrel_01',Y+'Butterfly_04',Y+'Moth_03',Y+'Goat_01',Y+'Muskrat_01'),
 'weald':C(Y+'Goat_01',Y+'CatlCow_01',G+'Deer_01',Y+'Butterfly_02',Y+'Donk_01',Y+'PigSt_01'),
 'colov':C(Y+'Goat_01',G+'Deer_01',Y+'MuskratCol_01',Y+'Moth_05',G+'Squirrel_01'),
 'valus':C(G+'Deer_01',Y+'Moth_06',G+'Squirrel_01',Y+'Goat_01'),'jerall':C(G+'Deer_01',G+'MousBk_01',Y+'WolfCol_02')}
WILD={'gold':C(Y+'WolfCol_01',Y+'MuskratCol_01',Y+'SnkDmAspis_01','Glb_Cre_LamiLess_01'),
 'niben':C('Glb_Cre_LandDreu_01',G+'LrgSpider_01',Y+'SnkDmAspis_01',Y+'MuskratDs_01','Cyr_Cre_Sprg_01'),
 'black':C(Y+'Muskrat_01',Y+'SnkDmAspis_01',Y+'RvNewt_01','Glb_Cre_LandDreu_01',G+'LrgSpider_01','Glb_Cre_LamiLess_01'),
 'heart':C(Y+'WolfCol_01',Y+'BearCol_01','Cyr_Cre_Sprg_01','Cyr_Cre_Gob_01',G+'LrgSpider_01'),
 'weald':C(Y+'WolfCol_01',Y+'BearCol_01','Cyr_Cre_Gob_01',Y+'Rat_01'),
 'colov':C(Y+'WolfCol_01',Y+'WolfCol_02',Y+'BearCol_01','Cyr_Cre_Gob_01','Cyr_Cre_Mino_01'),
 'valus':C(Y+'WolfCol_02',Y+'BearCol_01','Glb_Cre_TrollCave_01','Cyr_Cre_Sprg_01'),
 'jerall':C(Y+'WolfCol_02',Y+'BearCol_01','Glb_Cre_TrollFrost_01')}
WATER=C(Y+'FishSlOra_01',Y+'FishSlOra_01',Y+'FishSlRed_01',G+'FishPirana_01','Cyr_Cre_Dreu_01')
GOB=C('Cyr_Cre_Gob_01','Cyr_Cre_Gob_01','Cyr_Cre_GobSkm_01','Cyr_Cre_GobSkm_01','Cyr_Cre_GobBrs_01')
UND=C('Cyr_Und_Skel_01','Cyr_Und_SkelArc_01','Cyr_Und_RemLegionr01','Cyr_Und_Mum_01','Cyr_Und_Ghst_01','Cyr_Und_SkelAleCmp_01','Cyr_Und_WrthFad_01')
GHOST=C('Cyr_Und_Ghst_01','Cyr_Und_Ghst_01','Cyr_Und_WrthFad_01','Cyr_Und_Wrth_01');BONE=C('Cyr_Und_Skel_01','Cyr_Und_SkelArc_01','Cyr_Und_SkelAleCmp_01');ZOM=C('Cyr_Und_Mum_01')
MYTH=C('Glb_Cre_TrollCave_01','Cyr_Cre_Mino_01','Cyr_Cre_Sprg_01','Glb_Cre_Kobold_01','Glb_Cre_Gremlin_01','Glb_Cre_GolmM_01',G+'LrgSpider_02','Glb_Cre_LamiLess_01')
VERM=C(G+'RatCv_01',Y+'Rat_01',G+'Bat_01',G+'LrgSpider_03');DAE=C('scamp','clannfear','atronach_flame','atronach_frost')
def beast(e,reg):
    """Map an Oblivion levelled-list or creature id to a replacement, or None to leave it out."""
    m=lambda p:re.search(p,e,re.I)
    if m('^SE|(?<!un)dead|^CG|DASheo|Paradise|^Test|Kvatch|MQ16'):return None
    if m('Horse'):return known[('t_cyr_fau_hrssadlst_01')],'a'
    if m('Sheep|^Cow'):return rnd.choice(C(Y+'Goat_01',Y+'CatlCow_01')),'a'
    if m('Deer|Buck|Doe'):return known['t_glb_fau_deer_01'],'a'
    if m('Water|Slaughterfish'):return rnd.choice(WATER),'w'
    if m('MarauderB|Marauder'):return hostile('marauder'),'n'
    if m('Bandit|Highway|Mercenary|OrcAdv'):return hostile('bandit'),'n'
    if m('MythicDawn'):return hostile('cultist'),'n'
    if m('VampireBeast'):return rnd.choice(VERM),'c'
    if m('Vampire'):return hostile('vampire'),'n'
    if m('NecromancerLair'):return (hostile('necromancer'),'n') if rnd.random()<.45 else (rnd.choice(UND),'c')
    if m('Necromancer'):return hostile('necromancer'),'n'
    if m('ConjurerDaed'):return rnd.choice(DAE),'c'
    if m('ConjurerLair'):return (hostile('conjurer'),'n') if rnd.random()<.5 else (rnd.choice(DAE),'c')
    if m('Conjurer|Mage'):return hostile('conjurer'),'n'
    if m('Goblin'):return rnd.choice(GOB),'c'
    if m('Ethereal|Wraith|Ghost|Spectral|Etheral'):return rnd.choice(GHOST),'c'
    if m('Bones|Skeleton'):return rnd.choice(BONE),'c'
    if m('Zombie'):return rnd.choice(ZOM),'c'
    if m('Undead|Tomb|Ayleid'):return rnd.choice(UND),'c'
    if m('Daedr|Dremora|Scamp|Atronach|Imp\d*$'):return rnd.choice(DAE),'c'
    if m('Rat|Nuis|Nuiss'):return rnd.choice(VERM),'c'
    if m('Troll'):return known['t_glb_cre_trollcave_01'],'c'
    if m('Bear'):return known['t_cyr_fau_bearcol_01'],'c'
    if m('Mythic|Ogre|Minotaur|Beast|Tribesman'):return rnd.choice(MYTH),'c'
    if m('Wilderness|Road'):return rnd.choice(WILD[reg]),'c'
    return None
REG={tuple(map(int,k.split(','))):v for k,v in json.load(open(config.WORK+'/regions.json')).items()}
HID=hidden.hidden(R);W={r.id:r.d() for r in R if r.type=='WRLD'};wn={i:z(w[b'EDID']) for i,w in W.items()}
kids={i for i,w in W.items() if w.get(b'WNAM')==struct.pack('<I',TAM) and not re.search('MQ16|E3|Empty|TGTemple',wn[i])}
ref={r.id:r for r in R if r.type in('REFR','ACHR','ACRE')};cn={i:z(r.d().get(b'EDID',b'\0')) for i,r in cells.items()}
# interiors reachable on foot from Cyrodiil through visible doors
link=collections.defaultdict(set)
node=lambda r:('w',r.world) if r.world else ('c',r.cell)
for r in ref.values():
    if r.type=='REFR' and r.id not in HID and b'XTEL' in r.d():
        t=ref.get(struct.unpack_from('<I',r.d()[b'XTEL'])[0])
        if t:link[node(r)].add(node(t))
seen={('w',TAM)};todo=[('w',TAM)]
while todo:
    for n in link[todo.pop()]:
        if n in seen or (n[0]=='w' and n[1] not in kids) or (n[0]=='c' and re.match('SE[A-Z0-9]|Oblivion|Test',cn[n[1]])):continue
        seen.add(n);todo.append(n)
ints={n[1] for n in seen if n[0]=='c'};worlds={n[1] for n in seen if n[0]=='w'}
print('reachable interiors',len(ints),'worlds',[wn[w] for w in worlds])
sp=collections.defaultdict(list);skipped=collections.Counter()
def key(r,p):return '%06x'%r.cell if r.world is None else '%06x:%d:%d'%(r.world,p[0]//4096,p[1]//4096)
def add(k,i,p,rz=0,kind='n'):sp[k].append((i,*[round(v) for v in p],round(rz,2),kind))
def regof(p):return REG.get((int(p[0]//4096),int(p[1]//4096)),'heart')
for r in ref.values():
    if r.id in HID or not(r.cell in ints if r.world is None else r.world in worlds):continue
    d=r.d();b=B.get(struct.unpack('<I',d[b'NAME'])[0])
    if not b or b.type not in('NPC_','CREA','LVLC'):continue
    x,y,zz,_,_,rz=struct.unpack('<6f',d[b'DATA']);bd=b.d();e=z(bd[b'EDID']);p=(x,y,zz)
    if b.type=='NPC_':
        if re.search('(?<!un)dead|corpse|^test',e,re.I):continue
        if re.search('Guard|Legion|Watch',e):i=rnd.choice(guards)
        elif re.search('Bandit|Marauder|Highway',e):i=hostile('bandit')
        elif re.search('Necromancer',e):i=hostile('necromancer')
        elif re.search('Vampire',e):i=hostile('vampire')
        elif re.search('MythicDawn',e):i=hostile('cultist')
        else:
            rc=rname.get(struct.unpack('<I',bd[b'RNAM'])[0],'Imperial');rc=RM.get(rc,rc);i=make(rc,struct.unpack_from('<I',bd[b'ACBS'])[0]&1,256 if r.world is None else 512)
        add(key(r,p),i,p,rz)
    else:
        q=beast(e,regof(p) if r.world else 'heart')
        if q:add(key(r,p),q[0],p,rz,'n' if q[1]=='n' else 'w' if q[1]=='w' else 'c')
        else:skipped[re.sub(r'\d+$','',e)]+=1
I='Imperial';MIX={'gold':[I]*8+['Redguard']*4+['Breton','Wood Elf','High Elf','Nord'],'black':[I]*4+['Argonian']*5+['Khajiit']*5+['Orc','Wood Elf','Redguard','Breton'],
 'niben':[I]*8+['Dark Elf']*3+['Argonian']*2+['Khajiit']*2+['Orc','Breton'],'valus':[I]*6+['Dark Elf']*5+['Orc','Wood Elf','Breton'],
 'jerall':[I]*4+['Nord']*8+['Breton','Dark Elf','Orc'],'colov':[I]*8+['Orc','Nord','Breton','Wood Elf','Redguard'],'weald':[I]*8+['Breton','Wood Elf','High Elf','Orc'],'heart':[I]*9+['Breton','High Elf','Redguard','Nord','Wood Elf','Khajiit','Orc','Dark Elf','Argonian']}
npeds=collections.Counter()
for r in R:
    if r.type!='PGRD' or r.world not in worlds:continue
    pts=r.d().get(b'PGRP',b'');P=[struct.unpack_from('<3f',pts,o) for o in range(0,len(pts)-15,16)];P=[p for p in P if p[2]>20]
    if not P:continue
    city=r.world!=TAM
    if city and 'Kvatch' in wn[r.world]:continue
    for p in rnd.sample(P,min(len(P),4 if city else 1)):
        k=key(r,p);g=regof(p)
        if city:npeds[wn[r.world]]+=1;add(k,rnd.choice(guards) if rnd.random()<.15 else make(rnd.choice(MIX[g]),rnd.randint(0,1),1024),(p[0],p[1],p[2]+10),rnd.uniform(0,6.28))
        elif rnd.random()<.4:add(k,rnd.choice(AMB[g]),(p[0],p[1],p[2]+20),rnd.uniform(0,6.28),'c')
def mast(f):
    import os;return [('MAST',f.split('/')[-1].encode()+b'\0'),('DATA',struct.pack('<Q',os.path.getsize(f)))]
h=[('HEDR',struct.pack('<fI32s256sI',1.3,0,b'',b'Generated NPCs, personal use',len(recs)))]+[x for f in tes3.FILES for x in mast(f)]
open(config.BUILD+'/CyrodiilNPCs.omwaddon','wb').write(tes3.rec('TES3',h)+b''.join(recs))
with open(config.BUILD+'/scripts/cyrodiil/spawns.lua','w') as f:
    f.write('-- generated by tools/build_npcs.py: cell key -> flat string "record,x,y,z,yaw,kind;..."\nreturn {\n')
    for k,v in sorted(sp.items()):f.write("['%s']='%s',\n"%(k,';'.join('%s,%d,%d,%d,%s,%s'%e for e in v)))
    f.write('}\n')
# regions as rows of letters for the weather script
L={'gold':'g','niben':'n','black':'b','heart':'h','weald':'w','colov':'c','valus':'v','jerall':'j'};xs=[g[0] for g in REG];ys=[g[1] for g in REG]
with open(config.BUILD+'/scripts/cyrodiil/regions.lua','w') as f:
    f.write('-- generated: one letter per 4096-unit cell\nreturn {x0=%d,y0=%d,rows={\n'%(min(xs),min(ys))+''.join("'%s',\n"%''.join(L.get(REG.get((x,y)),'h') for x in range(min(xs),max(xs)+1)) for y in range(min(ys),max(ys)+1))+'}}\n')
print('records',len(recs),'pools',{k:len(v) for k,v in HP.items()},'peds',dict(npeds));print('spawns',sum(map(len,sp.values())),'cells',len(sp),collections.Counter(e[5] for v in sp.values() for e in v))
print('left out',skipped.most_common(25))
