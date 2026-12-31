"""The travelers on the roads: who they are, and the map of the roads. Used by build_npcs.py; the scripts travelers.lua, traveler.lua and roads.lua do the walking.
People: data/numbers/travelers.txt, append only:  ID | name | face from | clothes and level from (IDs in Project Cyrodiil).  ID: CYP_trav_<home>_<kind>_<n>
Roads: data/roads.txt, traced by roads.py."""
import struct,random,re
import tes3,config,numbering,talk
HOMES=('ImperialCity','Leyawiin','Bravil','Cheydinhal','Nibenay','Chorrol','Skingrad','Anvil','Colovia','Bruma') # nobody sets out from Kvatch any more
LAND={'ImperialCity':'heart','Leyawiin':'black','Bravil':'niben','Cheydinhal':'valus','Nibenay':'niben','Chorrol':'colov','Skingrad':'weald','Anvil':'gold','Colovia':'colov','Bruma':'jerall'}
# kind -> (how many for each home, whose clothes, class: our own copy of Morrowind's under another name, so that only these people say its lines)
KINDS={'traveler':(5,'Commoner|Scribe|Caretaker|Cook|Artist|Savant|Bard',('Commoner','Traveler')),'trader':(3,'^Merchant|Trader|Caravaner|Pawnbroker',('Trader Service','Traveling Trader')),
 'pilgrim':(3,'Pilgrim|Monk|Priest',('Pilgrim','Pilgrim')),'farmer':(2,'Farmer|Herder|Gardener',('Farmer','Farmer')),'mage':(2,'Commoner|Scribe|Savant|Mage|Sorcerer',('Mage','Mage')),
 'sellsword':(3,'Warrior|Knight|Archer|Barbarian|Spellsword|Scout|Rogue|Drillmaster|Master',('Warrior','Sellsword'))}
GOODS=('p_restore_health_b','p_restore_health_c','p_restore_fatigue_b','p_restore_magicka_b','p_cure_common_s','p_cure_poison_s','potion_cyro_brandy_01','potion_cyro_whiskey_01','ingred_bread_01','ingred_scales_01','ingred_pearl_01',
 'common_shirt_01','common_pants_02','common_shoes_03','expensive_ring_01','expensive_amulet_01','iron dagger','steel shortsword','repair_prongs','repair_journeyman_01','pick_apprentice_01','probe_apprentice_01','torch','bk_BriefHistoryEmpire1','bk_guide_to_vivec')
MIN={'traveler':1,'trader':2,'pilgrim':1,'farmer':1,'mage':4,'sellsword':6}
def classes():
    have={}
    for t,s in tes3.load(tes3.FILES[0],('CLAS',)):g=dict(reversed(s));have[tes3.z(g['NAME'])]=g
    return [tes3.rec('CLAS',[('NAME',b'CYP_trav_%s\0'%k.encode()),('FNAM',n.encode()+b'\0'),('CLDT',have[c]['CLDT'][:52]+struct.pack('<i',0)+have[c]['CLDT'][56:]),('DESC',b'One of the people on the roads of Cyrodiil.\0')]) for k,(_,_,(c,n)) in sorted(KINDS.items())]
def make(by,good,used,mix,grp):
    "The list, with whoever is missing made up."
    L=numbering.lines('travelers');have={l.split('|')[0] for l in L}
    names={} # (race, sex) -> names of people in the games' files
    for f in tes3.FILES:
        for _,s in tes3.load(f,('NPC_',)):
            g=dict(reversed(s));nm=tes3.z(g.get('FNAM',b''));used.add(nm) # nobody is called like anybody else
            if 'RNAM' in g and 'FLAG' in g and not re.search(r"(?i)\b(old|young|captain|father|mother|brother|sister|sir|lady|lord|dame|count|the|of|ser|legate|master|guard|archer|ghost|dead|dreamer|slave|smuggler|sailor|mage|warrior|priest|dark|commoner|bandit|soldier|imperial|legion|ordinator|vampire|spirit|king|queen|duke|general|knight|champion|agent|scout|trader|farmer|pilgrim)\b",nm) and re.fullmatch("[A-Z][A-Za-z' -]+",nm) and len(nm)>3:
                names.setdefault((grp(tes3.z(g['RNAM'])),struct.unpack('<I',g['FLAG'])[0]&1),[]).append(nm)
    names={k:sorted(set(v)) for k,v in names.items()}
    def name(r,race,sex):
        x,y=r.choice(names[race,sex]),r.choice(names[race,sex])
        if race=='Argonian': # one word in two halves: Leaps-Over and Whispers
            if '-' in x and '-' in y and ' ' not in x+y:return x.split('-')[0]+'-'+y.split('-',1)[1]
            return ''
        if race=='Khajiit':x,y=re.split("['-]",x)[-1].capitalize(),re.split("['-]",y)[-1]
        if race in('High Elf','Wood Elf','Khajiit') and ' ' not in x+y: # they go by one name: the first sound of one and the ending of another
            m,q=re.match('[^aeiouy]*[aeiouy]+[^aeiouy]{1,2}',x,re.I),re.search('[aeiouy]+[^aeiouy]+[aeiouy]+[^aeiouy]*$|[aeiouy]+[^aeiouy]+$',y)
            nm=m[0]+q[0] if m and q else '';nm=nm and r.choice(('','',"J'","Ra'","Ri'","S'","M'","Dar'"))+nm if race=='Khajiit' and not sex else nm;return nm if 5<=len(nm)<=11 and '-' not in nm else ''
        x,y=x.split(),y.split();return x[0]+' '+y[-1] if len(x)<3 and len(y)==2 else ''
    used|={l.split('|')[1] for l in L}
    for h in HOMES:
        for k,(n,who,_) in KINDS.items():
            for q in range(n):
                i='CYP_trav_%s_%s_%d'%(h,k,q)
                if i in have:continue
                r=random.Random(i);race=r.choice(mix[LAND[h]]);sex=int(r.random()<.45)
                if k=='mage' and race in('Orc','Khajiit','Nord','Redguard'):race='Breton'
                pool=by.get((race,sex)) or by['Imperial',sex];a=r.choice(pool);beast=race in('Argonian','Khajiit')
                fit=[p for p in good if p['sex']==sex and re.search(who,p['cls']) and (grp(p['race'])==race if beast else grp(p['race']) not in('Argonian','Khajiit'))]
                b=r.choice(fit or pool)
                for _ in range(4000):
                    nm=name(r,race,sex)
                    if nm and nm not in used:break
                else:raise SystemExit('no unused name left for '+i+' ('+race+', %d names)'%len(names[race,sex])+': add this person to data/numbers/travelers.txt by hand')
                used.add(nm);L.append('|'.join((i,nm,a['id'],b['id'])))
    if len({l.split('|')[1] for l in L})!=len(L):raise SystemExit('two travelers have one name')
    numbering.write('travelers',L);return L
def build(line,donor,gown,armor,robes):
    i,nm,a,b=line.split('|')
    if not(a in donor and b in donor):raise SystemExit('%s is made from %s and %s, but Project Cyrodiil no longer has both'%(i,a,b))
    a,b=donor[a],donor[b];g=a['g'];_,_,home,kind,_=i.split('_');r=random.Random('goods '+i)
    level=max(MIN[kind],min(20,struct.unpack_from('<h',b['g']['NPDT'])[0]));flag=struct.unpack('<I',g['FLAG'])[0]&~2|0x10 # numbers worked out from class and level; whoever dies stays dead (no respawning)
    stats=struct.pack('<hBBB3xi',level,50,0,0,r.randrange(150,450,10) if kind=='trader' else r.randrange(5,60));ai=bytearray(b['g']['AIDT']);ai[2]=30;ai[8:12]=bytes(4)
    s=[('NAME',i.encode()+b'\0')]+([('MODL',g['MODL'])] if 'MODL' in g else [])
    s+=[('FNAM',nm.encode('cp1252')+b'\0'),('RNAM',g['RNAM']),('CNAM',b'CYP_trav_%s\0'%kind.encode()),('ANAM',talk.faction(home).encode()+b'\0'),('BNAM',g['BNAM']),('KNAM',g['KNAM']),('NPDT',stats),('FLAG',struct.pack('<I',flag))]
    wear=[c for t,c in b['s'] if t=='NPCO' and not re.match(rb'(?i).{4}(pc_|.*key|.*note)',c)]
    if kind=='mage':wear=[c for c in wear if tes3.z(c[4:]).lower() not in gown|armor]+[struct.pack('<i32s',1,r.choice(robes['west' if home in talk.WEST or home=='Bruma' else 'east']).encode())]
    if kind=='trader':wear+=[struct.pack('<i32s',-r.randint(1,4) if x[0]=='p' else 1,x.encode()) for x in sorted(r.sample(GOODS,9))] # negative: bought goods come back
    return tes3.rec('NPC_',s+[('NPCO',c) for c in wear]+[('AIDT',bytes(ai)),('AI_W',struct.pack('<hhB8sB',0,5,0,bytes([60,20,10,0,0,0,0,0]),1))])
def check():
    have=set()
    for t,s in tes3.load(tes3.FILES[0]):
        if s and s[0][0]=='NAME':have.add(tes3.z(s[0][1]).lower())
    if bad:=[x for x in GOODS if x.lower() not in have]:raise SystemExit('there are no such goods: '+', '.join(bad))
def lua(L,soldiers,out):
    "The map of the roads and the list of people, for the scripts."
    t=open(config.DATA+'/roads.txt',encoding='utf8').read().splitlines();n=int(t[1].split()[1]);reg=t[0].split()[1:];e=t[3+n:]
    if len(e)!=int(t[2+n].split()[1]):raise SystemExit('data/roads.txt is not complete')
    with open(out+'/roads_data.lua','w',encoding='utf8',newline='\n') as f:
        f.write("-- generated by tools/build_npcs.py from data/roads.txt. nodes: x y z region town;  edges: node node length gap town%%|x y z of the points between\nreturn{regions={%s},\nnodes=[==[%s]==],\nedges=[==[%s]==]}\n"%(','.join("'%s'"%r for r in reg),'\n'.join(t[2:2+n]),'\n'.join(e)))
    P={}
    for l in L:_,_,h,k,_=l.split('|')[0].split('_');P.setdefault(h,{}).setdefault(k,[]).append(l.split('|')[0].lower())
    for h in HOMES:P[h]['patrol']=sorted(s.lower() for s in soldiers.get(h,()))
    if bad:=[h for h in HOMES if not P[h]['patrol']]:raise SystemExit('no soldiers live in '+', '.join(bad))
    with open(out+'/travelers_data.lua','w',encoding='utf8',newline='\n') as f:
        f.write('-- generated by tools/build_npcs.py: who may set out from where\nreturn{\n'+''.join('%s={\n%s},\n'%(h,''.join('%s={%s},\n'%(k,','.join("'%s'"%i for i in v)) for k,v in P[h].items())) for h in HOMES)+'}\n')
    print('travelers',len(L),'roads',n,'nodes',len(e),'edges')
