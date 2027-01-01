"""CyrodiilNPCs.omwaddon (people mixed from Project Cyrodiil's) + scripts/cyrodiil/spawns.lua, for all of Cyrodiil.

Who lives where is written down and does not change: data/numbers/cast.txt has the people, spawns.txt what stands where. Append only.
  cast.txt    ID | name | face from | clothes, class and stats from (IDs in Project Cyrodiil) | how far they wander, or "fights"
  spawns.txt  place | who | n person, c creature, w swimmer | direction, for path points.   A place is an Oblivion actor's number, or cell/path point
Only Oblivion actors, city worlds and pools missing from the lists are made up here, each with its own random numbers, so nobody depends on anybody
else. "python build.py accept" then adds them to the lists."""
import struct,random,re,collections,math,sys
import tes3,tes4,config,reach,release,numbering,talk,travelers,council,foes,guilds
config.ready()
from tes4 import z
import json,hidden
TAM=0x3c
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
foes_=[p for p in pc if not p['guard'] and re.search(r'_D_|pirate|bandit|smuggl|necro',p['id']+p['cls'],re.I)]
MAGE=re.compile('mage|sorc|witch|necro|warlock|heal|priest|conj|battle',re.I)
print('foes',len(foes_),'mages',sum(bool(MAGE.search(p['cls'])) for p in foes_+good));print('donors',{k:len(v) for k,v in by.items() if len(v)>3})
RM={'HighElf':'High Elf','DarkElf':'Dark Elf','WoodElf':'Wood Elf'}
CAST=numbering.lines('cast');SPAWN=numbering.lines('spawns');used={p['name'] for p in pc}|{l.split('|')[1] for l in CAST};recs=[]
donor={p['id']:p for p in pc}
ITEMS=json.load(open(config.WORK+'/items.json')) # from build_items.py: its records go into the same file, and people carry the keys their Oblivion originals had
rnd=None
def seed(what): # a fresh stream of random numbers for every newcomer
    global rnd
    rnd=random.Random(what)
# The captain, whom scripts/cyrodiil/travel.lua puts into the world twice: one man, but two records, because each can only name one journey. A journey names a place, and the cell unless it is Morrowind's open country. The
# distance decides about price and time, so the empty cell on the way to Cyrodiil is given the place where the ship really lands.
STOP='Imperial City Waterfront';SHIP={'CYP_captain_ebonheart':((18500,47800,0,0,0,0),STOP),'CYP_captain_waterfront':((20380,-102414,184,0,0,0),None)}
HOME={} # person -> the faction that stands for where they live, filled in below
def job_rank(job):return 0 if not job else 2 if job['flags']&0x3dff&~0x800 or job['spells'] else 1 if job['flags']&0x4000 else 0
# the heads of the Mages Guild halls, who teleport: person -> name of the place on their list. The window of guild.lua replaces the game's, which cannot ask a
# flat price; the journey named here only makes the word "Travel" appear in the conversation.
GUIDES={'CYP_Carahil':'Anvil','CYP_KudEi':'Bravil','CYP_JeanneFrasoric':'Bruma','CYP_Falcar':'Cheydinhal','CYP_Teekeeus':'Chorrol','CYP_RaminusPolus':'Imperial City, Arcane University','CYP_Dagail':'Leyawiin','CYP_AdrienneBerene':'Skingrad'}
SHIP.update({i:((18500,47800,0,0,0,0),STOP) for i in GUIDES})
# Everybody in the Mages Guild halls and at the Arcane University wears a robe (user, 29 December): the heads and the council the finest, the apprentices plainer ones. In the west in the Colovian
# cut, in the east in the Nibenese. Soldiers on guard there stay soldiers. Two people in one place wear different ones as long as there are enough.
ROBES={'head':['T_Imp_Ex_RobeNib_01','T_Imp_Ex_RobeNib_02','exquisite_robe_01'],
 'mage':['T_Imp_Et_RobeNib_01','T_Imp_Et_RobeNib_02','T_Imp_Et_RobeNib_03','T_Imp_Et_RobeNib_04','T_Bre_Et_Robe_01','extravagant_robe_01','extravagant_robe_01_a','extravagant_robe_01_b','extravagant_robe_01_c','extravagant_robe_01_r','extravagant_robe_01_h','extravagant_robe_01_t','extravagant_robe_02'],
 'west':['T_Imp_Ep_RobeCol_01','T_Imp_Ep_RobeCol_02','T_Imp_Ep_RobeCol_03','T_Imp_Ep_RobeCol_04','T_Bre_Ep_RobeWizard_01','expensive_robe_01','expensive_robe_02','expensive_robe_02_a','expensive_robe_03'],
 'east':['T_Imp_Ep_RobeNib_01','T_Imp_Ep_RobeNib_02','T_Imp_Ep_RobeNib_03','T_Imp_Ep_RobeNib_04','T_Com_Ep_Robe_01','expensive_robe_01','expensive_robe_02','expensive_robe_02_a','expensive_robe_03']}
GOWN,NOTMAGE=set(),set() # robes; armor
for f in tes3.FILES:
    for t,s in tes3.load(f,('CLOT','ARMO')):
        g=dict(reversed(s))
        if t=='ARMO':NOTMAGE.add(tes3.z(g['NAME']).lower())
        elif struct.unpack_from('<I',g['CTDT'])[0]==4:GOWN.add(tes3.z(g['NAME']).lower())
if bad:=[x for l in ROBES.values() for x in l if x.lower() not in GOWN]:raise SystemExit('there are no such robes: '+', '.join(bad))
ROBE={} # person -> robe, filled in below
def dress():
    seen=collections.defaultdict(collections.Counter)
    for l in SPAWN:
        place,i,kind=l.split('|')[:3]
        if kind!='n' or i in ROBE or i not in peaceful:continue
        r=cells[int(place.split('/')[0],16)] if '/' in place else ref[int(place,16)];world=r.world;cell=r.id if '/' in place else r.cell
        n=wn[world] if world is not None else z(cells[cell].d().get(b'FULL',b''))+' '+z(cells[cell].d().get(b'EDID',b''))
        if not re.search("Mages'? ?Guild|MagesGuild|ArcaneUniversity|Arch-?Mage|Chironasium|Lustratorium|Mage Quarters|Mystic Archives|Praxographical",n):continue
        k='head' if i in GUIDES or i in('CYP_HannibalTraven','CYP_Caranya','CYP_IrlavJarol') else ('west' if where[i] in talk.WEST or where[i]=='Bruma' else 'east') if 'Apprentice' in i or '_ped_' in i else 'mage'
        s=seen[where[i]];q=random.Random('robe '+i);l=ROBES[k]
        ROBE[i]=min(l,key=lambda x:(s[x],q.random()));s[ROBE[i]]+=1
def build(line):
    "One line of the cast as a record: face of one Project Cyrodiil person, everything else from another."
    i,nm,a,b,how=line.split('|')
    if not(a in donor and b in donor):raise SystemExit('%s is made from %s and %s, but Project Cyrodiil no longer has both'%(i,a,b))
    a,b=donor[a],donor[b];g=a['g'];fights=how=='fights';ai=bytearray(b['g']['AIDT']);ai[2]=90 if fights else 30;job=ITEMS['services'].get(i.lower());ai[8:12]=struct.pack('<I',job['flags'] if job else 0)
    if job and job['flags']&0x3dff:ai[4]=100 # whoever has something to sell reports a thief
    stats,flag=b['g']['NPDT'],struct.unpack('<I',g['FLAG'])[0]
    if job: # all numbers written out: people whose numbers the game works out get their services from their class
        flag&=~0x10;at=job['attributes'];lv=job['level'] or max(1,struct.unpack_from('<h',stats)[0])
        stats=struct.pack('<h8B27BxHHHBBBxi',lv,*at,*job['skills'],job['health'],job['magicka'],job['fatigue'],50,0,0,job['gold']);assert len(stats)==52
    stats=bytearray(foes.health(stats));stats[46 if len(stats)==52 else 4]=job_rank(job);stats=bytes(stats) # rank at home, see talk.py
    s=[('NAME',i.encode()+b'\0')]+([('MODL',g['MODL'])] if 'MODL' in g else [])
    s+=[('FNAM',nm.encode('cp1252')+b'\0'),('RNAM',g['RNAM']),('CNAM',b['g']['CNAM']),('ANAM',HOME.get(i,'').encode()+b'\0'),('BNAM',g['BNAM']),('KNAM',g['KNAM']),('NPDT',stats),('FLAG',struct.pack('<I',flag))]
    s+=[('NPCO',c) for t,c in b['s'] if t=='NPCO' and not re.match(rb'(?i).{4}(pc_|.*key|.*note)',c)]
    if i in ROBE:s=[(t,c) for t,c in s if t!='NPCO' or tes3.z(c[4:]).lower() not in GOWN|NOTMAGE]+[('NPCO',struct.pack('<i32s',1,ROBE[i].encode()))]
    if fights:s+=[(t,c) for t,c in b['s'] if t=='NPCS']
    s+=[('NPCO',struct.pack('<i32s',1,k.encode())) for k in ITEMS['keys'].get(i,())]
    if job:s+=[('NPCS',struct.pack('32s',k.encode())) for k in job['spells']]
    if i=='CYP_Ocato':s=council.ocato(s)
    if i in GUILD:s+=[('SCRI',guilds.script(GUILD[i]))]
    return tes3.rec('NPC_',s+[('AIDT',bytes(ai)),('AI_W',struct.pack('<hhB8sB',256 if fights else int(how),5,0,bytes([60,20,10,0,0,0,0,0]),1))]+([('DODT',struct.pack('<6f',*SHIP[i][0]))]+([('DNAM',SHIP[i][1].encode()+b'\0')] if SHIP[i][1] else []) if i in SHIP else []))
def make(i,race,sex,wander):
    "A new person. The ID tells which Oblivion actor or spot they stand for."
    if any(l.startswith(i+'|') for l in CAST):return i
    pool=by.get((race,sex)) or by['Imperial',sex];a=rnd.choice(pool)
    # outfit donor: same sex; beasts only from beasts (boots/helmets don't fit)
    beast=race in('Argonian','Khajiit')
    b=rnd.choice(pool if beast else [p for p in good if p['sex']==sex and grpof(p['race']) not in('Argonian','Khajiit') and p['cls'] not in('Noble',)])
    same=[p for p in pool if p['race']==a['race']] or pool
    for _ in range(60):
        f=rnd.choice(same)['name'].split();l=rnd.choice(same)['name'].split();nm=f[0]+(' '+l[-1] if len(l)>1 else '')
        if nm not in used:break
    else:raise SystemExit('no unused name left for '+i+': add this person to data/numbers/cast.txt by hand') # every name is unique
    used.add(nm);CAST.append('%s|%s|%s|%s|%d'%(i,nm,a['id'],b['id'],wander));return i
HN={'bandit':40,'marauder':30,'necromancer':25,'conjurer':25,'vampire':20,'cultist':15}
HP={r:[l.split('|')[0] for l in CAST if re.match('CYP_%s_\\d+\\|'%r,l)] for r in HN}
for role,n in HN.items(): # shared pools: fighters, mages, vampires
    while len(HP[role])<n:
        i='CYP_%s_%02d'%(role,len(HP[role]));seed(i);mage=role in('necromancer','conjurer')
        b=rnd.choice([p for p in foes_+good if bool(MAGE.search(p['cls']))==mage and (mage or p in foes_ or re.search('warrior|rogue|archer|knight|barbarian|scout',p['cls'],re.I))])
        a=rnd.choice([p for p in by[grpof(b['race']),b['sex']] or [b] if p['race']==b['race']] or [b]);CAST.append('%s|%s|%s|%s|fights'%(i,role.capitalize(),a['id'],b['id']));HP[role].append(i)
def hostile(role):return rnd.choice(HP[role])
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
    if m(r'Daedr|Dremora|Scamp|Atronach|Imp\d*$'):return rnd.choice(DAE),'c'
    if m('Rat|Nuis|Nuiss'):return rnd.choice(VERM),'c'
    if m('Troll'):return known['t_glb_cre_trollcave_01'],'c'
    if m('Bear'):return known['t_cyr_fau_bearcol_01'],'c'
    if m('Mythic|Ogre|Minotaur|Beast|Tribesman'):return rnd.choice(MYTH),'c'
    if m('Wilderness|Road'):return rnd.choice(WILD[reg]),'c'
    return None
REG={tuple(map(int,k.split(','))):v for k,v in json.load(open(config.WORK+'/regions.json')).items()}
HID=hidden.hidden(R);W={r.id:r.d() for r in R if r.type=='WRLD'};wn={i:z(w[b'EDID']) for i,w in W.items()}
ref={r.id:r for r in R if r.type in('REFR','ACHR','ACRE')}
ints,worlds,_,_=reach.reach(R,HID) # the quest places of reach.py stay without people
times=collections.Counter(struct.unpack('<I',r.d()[b'NAME'])[0] for r in ref.values() if r.type=='ACHR')
print('reachable interiors',len(ints),'worlds',[wn[w] for w in worlds])
listed={l.split('|')[0] for l in SPAWN};skipped=collections.Counter()
def new(place,who,kind,*yaw):SPAWN.append('|'.join((place,who,kind,*yaw)))
def regof(p):return REG.get((int(p[0]//4096),int(p[1]//4096)),'heart')
for r in ref.values():
    if '%06x'%r.id in listed or r.id in HID or not(r.cell in ints if r.world is None else r.world in worlds):continue
    d=r.d();b=B.get(struct.unpack('<I',d[b'NAME'])[0])
    if not b or b.type not in('NPC_','CREA','LVLC'):continue
    bd=b.d();e=z(bd[b'EDID']);place='%06x'%r.id;seed(place)
    if b.type=='NPC_':
        if re.search('(?<!un)dead|corpse|^test',e,re.I):continue
        if re.search('Guard|Legion|Watch',e):i=rnd.choice(guards)
        elif re.search('Bandit|Marauder|Highway',e):i=hostile('bandit')
        elif re.search('Necromancer',e):i=hostile('necromancer')
        elif re.search('Vampire',e):i=hostile('vampire')
        elif re.search('MythicDawn',e):i=hostile('cultist')
        else:
            rc=rname.get(struct.unpack('<I',bd[b'RNAM'])[0],'Imperial');rc=RM.get(rc,rc);i=make('CYP_'+e+('_'+place if times[b.id]>1 else ''),rc,struct.unpack_from('<I',bd[b'ACBS'])[0]&1,256 if r.world is None else 512)
        new(place,i,'n')
    else:
        q=beast(e,regof(struct.unpack_from('<2f',d[b'DATA'])) if r.world else 'heart')
        if q:new(place,q[0],'c' if q[1]=='a' else q[1])
        else:skipped[re.sub(r'\d+$','',e)]+=1
I='Imperial';MIX={'gold':[I]*8+['Redguard']*4+['Breton','Wood Elf','High Elf','Nord'],'black':[I]*4+['Argonian']*5+['Khajiit']*5+['Orc','Wood Elf','Redguard','Breton'],
 'niben':[I]*8+['Dark Elf']*3+['Argonian']*2+['Khajiit']*2+['Orc','Breton'],'valus':[I]*6+['Dark Elf']*5+['Orc','Wood Elf','Breton'],
 'jerall':[I]*4+['Nord']*8+['Breton','Dark Elf','Orc'],'colov':[I]*8+['Orc','Nord','Breton','Wood Elf','Redguard'],'weald':[I]*8+['Breton','Wood Elf','High Elf','Orc'],'heart':[I]*9+['Breton','High Elf','Redguard','Nord','Wood Elf','Khajiit','Orc','Dark Elf','Argonian']}
lived={cells[int(p[:6],16)].world for p in listed if '/' in p};paths={}
for r in R: # streets and paths of worlds that have nobody yet
    if r.type!='PGRD' or r.world is None:continue
    pts=r.d().get(b'PGRP',b'');paths[r.cell]=P=[struct.unpack_from('<3f',pts,o) for o in range(0,len(pts)-15,16)];city=r.world!=TAM
    if r.world not in worlds or r.world in lived or city and 'Kvatch' in wn[r.world]:continue
    N=[n for n,p in enumerate(P) if p[2]>20 and P.index(p)==n];seed('path %06x'%r.cell)
    for n in rnd.sample(N,min(len(N),4 if city else 1)):
        g=regof(P[n]);place='%06x/%d'%(r.cell,n);yaw=str(round(rnd.uniform(0,6.28),2))
        if city:new(place,rnd.choice(guards) if rnd.random()<.15 else make('CYP_ped_%06x_%d'%(r.cell,n),rnd.choice(MIX[g]),rnd.randint(0,1),1024),'n',yaw)
        elif rnd.random()<.4:new(place,rnd.choice(AMB[g]),'c',yaw)
# --- levels, as in Morrowind: a kind of creature appears once the player has reached the level at which Morrowind's, Tamriel Data's and Project Cyrodiil's own
# lists first show it, or its own level if it is in none that mixes kinds. Until then something weaker from the same surroundings takes its place, which is the
# same as drawing from a list with "all levels up to the player's". People have fixed levels, there as here.
WILDLY={};CL={};mixed=collections.defaultdict(list)
for f in tes3.FILES:
    for t,x in tes3.load(f,('CREA','LEVC')):
        g=dict(reversed(x))
        if t=='CREA':CL[tes3.z(g['NAME']).lower()]=(struct.unpack_from('<ii',g['NPDT'])[1],struct.unpack_from('<HB',g['AIDT'])[1])
        else:
            l=[];c=None
            for a,b in x:
                if a=='CNAM':c=tes3.z(b).lower()
                elif a=='INTV' and c:l.append((c,struct.unpack('<h',b)[0]));c=None
            if len({c for c,_ in l})>1 and len({v for _,v in l})>1:
                for c,v in l:mixed[c].append(v)
def level(c):
    own=CL[c.lower()][0];l=sorted(mixed.get(c.lower(),()));return max(1,min(own,l[len(l)//2] if l else own))
CAVE=VERM+C(G+'LrgSpider_01','Glb_Cre_Kobold_01','Glb_Cre_Gremlin_01','Glb_Cre_GolmM_01',G+'LrgSpider_02','Glb_Cre_TrollCave_01','Cyr_Cre_Mino_01')
LADDER={}
def ladder(i,reg):
    "Number of the list of weaker stand-ins for this creature here, or '' if it may always be there."
    if i.lower() not in CL or CL[i.lower()][1]<70 or level(i)<2:return ''
    pool=GOB if i in GOB else DAE if i in DAE else UND+GHOST if i in UND+GHOST+BONE+ZOM else WATER if i in WATER else WILD[reg]+C(Y+'Rat_01') if reg else CAVE
    l=sorted({(level(c),c) for c in pool if level(c)<level(i) and CL[c.lower()][1]>=70});return LADDER.setdefault((level(i),tuple(l)),len(LADDER)+1) if l else ''
sp=collections.defaultdict(list);names={l.split('|')[0] for l in CAST}
assert len({n.lower() for n in names})==len(CAST) and len({l.split('|')[0] for l in SPAWN})==len(SPAWN),'something is listed twice'
for l in SPAWN:
    place,i,kind,*yaw=l.split('|')
    if i not in names and i not in guards and i.lower() not in known:raise SystemExit('spawns.txt places %s, which does not exist'%i)
    if '/' in place:
        c,n=place.split('/');r=cells[int(c,16)];x,y,q=paths[r.id][int(n)];q+=10 if kind=='n' else 20;rz=float(yaw[0]);home=r.id
    else:r=ref[int(place,16)];x,y,q,_,_,rz=struct.unpack('<6f',r.d()[b'DATA']);home=r.cell
    sp['%06x'%home if r.world is None else '%06x:%d:%d'%(r.world,x//4096,y//4096)].append((i,round(x),round(y),round(q),round(rz,2),kind if kind=='n' else kind+str(ladder(i,regof((x,y)) if r.world is not None else None)),place))
# Kvatch fell to a forest fire, not to an attack: the Daedra and Dremora of Oblivion's story, the only ones listed in its streets, stay away (user, 26 December).
# Their lines in cast.txt and spawns.txt are permanent and remain; spawner.lua takes them out of older saves.
for k in [k for k in sp if ':' in k and 'Kvatch' in wn[int(k[:6],16)]]:
    if any(e[0] not in DAE and 'Dremora' not in e[0] for e in sp[k]):raise SystemExit('somebody else lives in the streets of Kvatch: '+k)
    print('kept out of Kvatch',k,[e[0] for e in sp.pop(k)])
# Nobody in the Arena, neither on the old floor nor on the new one: it is an empty venue for other modders (user, 31 December). The Bloodworks below keep their people.
VENUE=(0x01c60f,0x091b46)
for c in VENUE:print('kept out of the Arena',[e[0] for e in sp.pop('%06x'%c,())])
# --- where everybody lives: the nearest city by the doors, else the country east or west
node=lambda r:r.world or r.cell;near=collections.defaultdict(list);home={}
CITYOF={w:('ImperialCity' if n.startswith('IC') else 'Kvatch' if 'Kvatch' in n else n.replace('CastleCourtyard','').replace('World','')) for w,n in wn.items() if w in worlds and w!=TAM}
GATES=[(*struct.unpack_from('<2f',r.d()[b'DATA']),CITYOF[r.world]) for r in ref.values() if r.world in CITYOF and r.type=='REFR' and b'XMRK' in r.d()]
GATES+=[(*struct.unpack_from('<2f',r.d()[b'DATA']),'Kvatch') for r in ref.values() if r.world==TAM and b'XMRK' in r.d() and z(r.d().get(b'FULL',b''))=='Kvatch'] # the camp by the gate
def country(p):
    if abs(p[0]-17800)<9000 and abs(p[1]-45500)<7500:return 'ImperialCity' # the Waterfront
    d,h=min((max(abs(p[0]-x),abs(p[1]-y)),h) for x,y,h in GATES)
    if d<9000:return h
    k=regof(p);return 'Colovia' if k in('gold','weald','colov') or k in('jerall','snow') and p[0]<0 else 'Nibenay'
for r in sorted((r for r in ref.values() if r.type=='REFR' and r.id not in HID and b'XTEL' in r.d()),key=lambda r:r.id):
    t=ref.get(struct.unpack('<I',r.d()[b'XTEL'][:4])[0])
    if t and node(t) not in W:near[node(r)].append((node(t),struct.unpack_from('<2f',r.d()[b'DATA'])))
todo=collections.deque()
for w in sorted(CITYOF):
    for c,_ in near[w]:
        if c not in home:home[c]=CITYOF[w];todo.append(c)
for c,p in near[TAM]:
    if c not in home:home[c]=country(p);todo.append(c)
while todo:
    c=todo.popleft()
    for n,_ in near[c]:
        if n not in home:home[n]=home[c];todo.append(n)
where={};SHOPS=[];KEEP={};peaceful={l.split('|')[0] for l in CAST if not l.endswith('|fights')}
for l in SPAWN:
    place,i=l.split('|')[:2]
    if i not in peaceful or i in where:continue
    if '/' in place:c,n=place.split('/');r=cells[int(c,16)];p=paths[r.id][int(n)];cell,world=r.id,r.world
    else:r=ref[int(place,16)];p=struct.unpack_from('<2f',r.d()[b'DATA']);cell,world=r.cell,r.world
    where[i]=(home.get(cell) if world is None else CITYOF.get(world) or country(p)) or 'Nibenay';job=ITEMS['services'].get(i.lower())
    if job and world is None and job['flags']&0x2010==0x2010 and not job['flags']&0x10b:KEEP[i]=(cell,job['flags'])
    if job and world is None and job['flags']&0x3dff:
        n=re.sub(r'(,| - ).*| (Basement|Upstairs|Private .*|(1st|2nd|3rd|First|Second) Floor)$','',z(cells[cell].d().get(b'FULL',b''))).strip()
        n='the '+re.search("(Mages|Fighters)",n)[1]+' Guild' if re.search("(Mages|Fighters)'? Guild",n) else 'the chapel' if 'Chapel' in n else n
        if n and not re.search('Castle|Palace|House$|Cabin|Sanctuary|Tower|Smithy|Cellar|Interior',n) or 'Boarding' in n:SHOPS.append((where[i],n,job['flags']))
where.update({i:'ImperialCity' for i in SHIP if i not in GUIDES});HOME.update({i:talk.faction(h) for i,h in where.items()});print('homes',collections.Counter(where.values()),'nowhere',sorted(peaceful-set(where)))
dress();GUILD=guilds.members(SPAWN,ref,B,peaceful,ROBE);print('guild marks',dict(collections.Counter(GUILD.values())));print('robes',len(ROBE),collections.Counter(ROBE.values()));print('  who',{h:sum(where[i]==h for i in ROBE) for h in talk.HOMES})
# --- guards. Project Cyrodiil has only those of Anvil, who stand on every post in spawns.txt. In Anvil they stay; everywhere else a soldier of the Imperial Legion
# takes the post (user, 25 December): the same sex and the same patrol, but armor, skills and faces of Morrowind's "Imperial Guard". They belong to their city like
# everybody else. ID: CYP_guard_<home>_<the end of the replaced one's ID>
SOLDIER='Imperial Guard';FACES=collections.defaultdict(set)
for f in tes3.FILES[:3]:
    for t,s in tes3.load(f,('NPC_',)):
        g=dict(reversed(s))
        if tes3.z(g['NAME'])==SOLDIER:soldier=s
        if 'BNAM' in g and '_v_' not in tes3.z(g['BNAM']).lower():
            k=tes3.z(g['RNAM']),struct.unpack('<I',g['FLAG'])[0]&1
            if tes3.z(g['BNAM']).lower().startswith('b_n_'+k[0].lower()):FACES[k].add((tes3.z(g['BNAM']).lower(),tes3.z(g['KNAM']).lower()))
SOLDIERS={}
def soldier_for(place,i):
    if i not in guards:return i
    if '/' in place:c,n=place.split('/');r=cells[int(c,16)];p=paths[r.id][int(n)];cell,world=r.id,r.world
    else:r=ref[int(place,16)];p=struct.unpack_from('<2f',r.d()[b'DATA']);cell,world=r.cell,r.world
    h=(home.get(cell) if world is None else CITYOF.get(world) or country(p)) or 'Nibenay'
    if h=='Anvil':return i
    me='CYP_guard_%s_%s'%(h,i.split('Guard_')[1])
    if me not in SOLDIERS:
        old=donor[i]['g'];sex=donor[i]['sex'];q=random.Random(me);race='Imperial' if sex or q.random()<.75 else q.choice(('Nord','Redguard','Breton'));head,hair=q.choice(sorted(FACES[race,sex]))
        stats=bytearray(dict(soldier)['NPDT']);stats[46]=0 # no rank at home: neither shopkeeper nor teacher
        new_={'NAME':me.encode()+b'\0','RNAM':race.encode()+b'\0','ANAM':talk.faction(h).encode()+b'\0','BNAM':head.encode()+b'\0','KNAM':hair.encode()+b'\0','NPDT':bytes(stats),'FLAG':struct.pack('<I',struct.unpack('<I',dict(soldier)['FLAG'])[0]&~1|sex),
         'AIDT':dict(soldier)['AIDT'][:5]+bytes(7),'AI_W':old['AI_W']} # like the man he stands in for: how far he walks
        SOLDIERS[me]=tes3.rec('NPC_',[(a,new_.get(a,b)) for a,b in soldier]+[('SCRI',guilds.script('legion'))])
    return me
posts=collections.Counter()
for k,l in sp.items():
    for n,(i,*e,place) in enumerate(l):
        me=soldier_for(place,i);l[n]=(me,*e)
        if i in guards:posts[me.split('_')[2] if me!=i else 'Anvil, unchanged']+=1
print('guard posts',dict(posts),'soldiers',len(SOLDIERS))
# --- people on the roads: never placed here, travelers.lua lets them set out
travelers.check();ROAD=travelers.make(by,good,set(used),MIX,grpof);TRAV=[travelers.build(l,donor,GOWN,NOTMAGE,ROBES) for l in ROAD]
patrol=collections.defaultdict(list)
for me in SOLDIERS:patrol[me.split('_')[2]].append(me)
patrol['Anvil']=patrol['Colovia'] # on the roads it is always the Legion; Anvil's own guards stay in Anvil (user, 30 December)
travelers.lua(ROAD,patrol,config.BUILD+'/scripts/cyrodiil')
council.lua(ref.values(),B,config.BUILD+'/scripts/cyrodiil')
# --- rooms to let. Oblivion marks some beds for rent, by a "rent" variable or by an owner who is never there; other inns simply have guest beds
FULL=lambda c:z(cells[c].d().get(b'FULL',b''));BEDS=collections.defaultdict(list);LOCKS=collections.defaultdict(list);tel=collections.defaultdict(list)
isbed={r.id for r in R if r.type=='FURN' and (re.search(r'(?i)\bbed(roll)?\b',z(r.d().get(b'FULL',b''))) or re.search('(?i)bed(0|roll|crawl)',z(r.d()[b'EDID'])))};oid=lambda d,k:struct.unpack('<I',d[k])[0] if k in d else None
for r in sorted(ref.values(),key=lambda r:r.id):
    if r.type!='REFR' or r.world is not None or r.id in HID:continue
    d=r.d();b=B.get(oid(d,b'NAME'));p=struct.unpack_from('<3f',d[b'DATA'])
    if b and b.id in isbed:o=B.get(oid(d,b'XOWN'));BEDS[r.cell].append((r.id,z(o.d().get(b'EDID',b'')) if o else '',o.type if o else '',b'XGLB' in d,p))
    if b and b.type=='DOOR':
        t=ref.get(struct.unpack('<I',d[b'XTEL'][:4])[0]) if b'XTEL' in d else None
        if t and t.world is None:tel[r.cell].append((r.id,t.cell))
        if b'XLOC' in d and not(t and t.world is not None):LOCKS[r.cell].append((r.id,t.cell if t else None,p))
INNS={}
for i,(cell,flags) in sorted(KEEP.items()):
    me=i[4:];g=[cell];guest=lambda c:re.search('Room|Lodging|Upstairs|Floor|Deck|Guest',FULL(c)) or FULL(c)==FULL(cell)
    for _,t in tel[cell]: # the rooms above or beside, not a neighbour's house that shares a cellar
        if t not in g and guest(t):g+=[t]+[u for _,u in tel[t] if u not in g and u!=t and guest(u)]
    if not any(b[1]!=me for c in g for b in BEDS[c]) and len(BEDS[cell])<2:g+=[t for _,t in tel[cell] if t not in g and 'Basement' in FULL(t)]
    all_=[(c,b) for c in dict.fromkeys(g) for b in BEDS[c]];patron=lambda b:b[2]=='NPC_' and b[1] not in(me,'Abhuki')
    for l in([x for x in all_ if x[1][3] or x[1][1]=='Abhuki' and me!='Abhuki'],[x for x in all_ if x[0]!=cell and not patron(x[1]) and (x[1][1]!=me or len(g)>1)],[x for x in all_ if not x[1][1]],[x for x in all_ if x[1][1]==me][1:]):
        if l:break
    if not l:continue
    doors=set()
    for c,b in l:
        for q,t,p in LOCKS[c]:
            if t is None and max(abs(p[0]-b[4][0]),abs(p[1]-b[4][1]))<700 and abs(p[2]-b[4][2])<200:doors.add(q)
        doors|={q for a in g for q,t,p in LOCKS[a] if t==c}
    doors|={q for a in g for q,t,p in LOCKS[a] if t in g} # stairs on the way
    if '--inns' in sys.argv:print(FULL(cell),'| still locked, distance to the nearest guest bed',[('%06x'%q,FULL(t) if t else 'room door',round(min(max(abs(p[0]-b[4][0]),abs(p[1]-b[4][1])) for c,b in l if c==a) if any(c==a for c,_ in l) else -1)) for a in g for q,t,p in LOCKS[a] if q not in doors])
    INNS[i]=([b[0] for _,b in l],sorted(doors),FULL(cell))
SHOPS=[(h,n,f|(talk.LETS if any(k[1]==f and re.sub('[^a-z]','',n.lower()) in re.sub('[^a-z]','',INNS[i][2].lower()) for i,k in KEEP.items() if i in INNS) else 0)) for h,n,f in SHOPS]
print('rooms to let',len(INNS),'of',len(KEEP),'without',[FULL(c) for i,(c,_) in KEEP.items() if i not in INNS]);[print('  ',v[2],'beds',len(v[0]),'doors',len(v[1])) for v in INNS.values()]
# --- where one arrives in a guild hall: just inside its entrance
ARRIVE={}
for i,n in GUIDES.items():
    c=next(ref[int(l.split('|')[0],16)].cell for l in SPAWN if l.split('|')[1]==i)
    l=[(r.world is None,r.id,struct.unpack_from('<6f',r.d()[b'XTEL'],4)) for r in ref.values() if r.type=='REFR' and b'XTEL' in r.d() and (t:=ref.get(struct.unpack('<I',r.d()[b'XTEL'][:4])[0])) and t.cell==c and node(r)!=c];ARRIVE[i]=(n,c,min(l)[2])
# --- where Divine Intervention leads: in front of the chapel of each city, where one comes out of its main door. The first is also the answer when nothing else fits
TEMPLES=[('Imperial City',0x15401),('Anvil',0x309b8),('Bravil',0x31311),('Bruma',0x3088d),('Cheydinhal',0x30c19),('Chorrol',0x1c855),('Kvatch',0x2a298),('Leyawiin',0x30fa0),('Skingrad',0x27dbc)]
SPOTS=[(n,ref[struct.unpack('<I',ref[i].d()[b'XTEL'][:4])[0]].cell,struct.unpack_from('<6f',ref[i].d()[b'XTEL'],4)) for n,i in TEMPLES]
SHARED=set(CITYOF)|{TAM};nearest=lambda p:min(((s[2][0]-p[0])**2+(s[2][1]-p[1])**2,k) for k,s in enumerate(SPOTS))
links=collections.defaultdict(list) # rooms and separate lands, from the open country inward
for r in sorted((r for r in ref.values() if r.type=='REFR' and r.id not in HID and b'XTEL' in r.d()),key=lambda r:r.id):
    t=ref.get(struct.unpack('<I',r.d()[b'XTEL'][:4])[0])
    if t and node(t) not in SHARED:links[node(r)].append((node(t),struct.unpack_from('<2f',r.d()[b'DATA'])))
TEMPLE={}
for _,k,c in sorted((*nearest(p),c) for w in SHARED for c,p in links[w]):TEMPLE.setdefault(c,k)
todo=collections.deque(TEMPLE)
while todo:
    c=todo.popleft()
    for n,_ in links[c]:
        if n not in TEMPLE:TEMPLE[n]=TEMPLE[c];todo.append(n)
print('nearest temple',{s[0]:sum(v==k for v in TEMPLE.values()) for k,s in enumerate(SPOTS)})
with open(config.BUILD+'/scripts/cyrodiil/places.lua','w',encoding='utf8',newline='\n') as f:
    w=f.write;w('-- generated by tools/build_npcs.py\nlocal P={guides={\n');[w("['%s']={name='%s',cell=0x%06x,x=%.1f,y=%.1f,z=%.1f,yaw=%.2f},\n"%(i.lower(),n,c,*q[:3],q[5])) for i,(n,c,q) in sorted(ARRIVE.items(),key=lambda a:a[1][0])]
    w('},\ninns={\n');[w("['%s']={room='%s',beds={%s},doors={%s}},\n"%(i.lower(),talk.room(i).lower(),','.join("'%06x'"%b for b in bs),','.join("'%06x'"%b for b in ds))) for i,(bs,ds,_) in sorted(INNS.items())];w('},\ntemples={\n')
    [w("{name='%s',cell=0x%06x,x=%.1f,y=%.1f,z=%.1f,yaw=%.2f},\n"%(n,c,*q[:3],q[5])) for n,c,q in SPOTS]
    w('},\nnear={ -- for each temple, the interiors closest to it\n');[w("'%s',\n"%''.join('%06x'%c for c in sorted(TEMPLE) if TEMPLE[c]==k)) for k in range(len(SPOTS))];w('},\nrobes={ -- who wears a robe, for saves from before 0.7.3\n');[w("['%s']='%s',\n"%(i.lower(),r.lower())) for i,r in sorted(ROBE.items())];w('}}\nreturn P\n')
TALK,lines=talk.build(SHOPS,guards,GUIDES,INNS);QUIET,quiet=talk.quiet();TALK+=QUIET;print('dialogue lines',lines,'that nobody says in Cyrodiil',quiet);[print(h,*t) for h,t in talk.directory(SHOPS).items()]
ENEMIES=foes.records(CAST,donor,foes_+good,grpof);foes.lua(config.BUILD+'/scripts/cyrodiil');print('human enemies',len(ENEMIES))
recs=guilds.records()+[build(l) for l in CAST]+ENEMIES+TRAV+travelers.classes()+council.records(donor)+[SOLDIERS[k] for k in sorted(SOLDIERS)];things=tes3.rec('CELL',[('NAME',STOP.encode()+b'\0'),('DATA',struct.pack('<Iii',1,0,0)),('AMBI',bytes(16))])+open(config.WORK+'/items.bin','rb').read();numbering.write('cast',CAST);numbering.write('spawns',SPAWN)
def mast(n,f):
    import os;return [('MAST',n.encode()+b'\0'),('DATA',struct.pack('<Q',os.path.getsize(f)))]
h=[('HEDR',struct.pack('<fI32s256sI',1.3,0,b'',release.TITLE+release.UNOFFICIAL,len(recs)+1+len(TALK)+ITEMS['records']))]+[x for n,f in zip(tes3.NAMES,tes3.FILES) for x in mast(n,f)]
with open(config.BUILD+'/scripts/cyrodiil/levels.lua','w',encoding='utf8',newline='\n') as f:
    f.write("-- generated by tools/build_npcs.py: the player's level at which a creature appears, and the weaker ones that stand in for it until then\nreturn{\n"+''.join("{%d,{%s}},\n"%(v,','.join("{%d,'%s'}"%c for c in l)) for (v,l),_ in sorted(LADDER.items(),key=lambda x:x[1]))+'}\n')
print('creature lists',len(LADDER),'appear from',sorted(((level(i),i) for i in {l.split('|')[1] for l in SPAWN if l.split('|')[2]!='n'} if CL[i.lower()][1]>=70)))
open(config.BUILD+'/CyrodiilNPCs.omwaddon','wb').write(tes3.rec('TES3',h)+b''.join(TALK)+b''.join(recs)+things)
with open(config.BUILD+'/scripts/cyrodiil/spawns.lua','w') as f:
    f.write('-- generated by tools/build_npcs.py: cell key -> flat string "record,x,y,z,yaw,kind;..."\nreturn {\n')
    for k,v in sorted(sp.items()):f.write("['%s']='%s',\n"%(k,';'.join('%s,%d,%d,%d,%s,%s'%e for e in v)))
    f.write('}\n')
# regions as rows of letters for the weather script
L={'gold':'g','niben':'n','black':'b','heart':'h','weald':'w','colov':'c','valus':'v','jerall':'j'};xs=[g[0] for g in REG];ys=[g[1] for g in REG]
with open(config.BUILD+'/scripts/cyrodiil/regions.lua','w') as f:
    f.write('-- generated: one letter per 4096-unit cell\nreturn {x0=%d,y0=%d,rows={\n'%(min(xs),min(ys))+''.join("'%s',\n"%''.join(L.get(REG.get((x,y)),'h') for x in range(min(xs),max(xs)+1)) for y in range(min(ys),max(ys)+1))+'}}\n')
print('new since the lists were last accepted: people',len(CAST)-len(numbering.lines('cast')),'places',len(SPAWN)-len(numbering.lines('spawns')));print('records',len(recs),'pools',{k:len(v) for k,v in HP.items()});print('spawns',sum(map(len,sp.values())),'cells',len(sp),collections.Counter(e[5] for v in sp.values() for e in v))
print('left out',skipped.most_common(25))
