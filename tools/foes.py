"""Human enemies: bandits, marauders, necromancers, conjurers, vampires and cultists. Every kind exists at several levels, and spawner.lua picks one that fits the player when it places somebody, as it
does with creatures. Faces come from the people of data/numbers/cast.txt, clothes from Project Cyrodiil's people; armor and weapons only as good as the level allows. Attributes, skills, health and
magicka are left to the game, which works them out from race, class and level exactly as for Morrowind's own bandits (the "autocalc" flag).
IDs: CYP_bandit_L05_3 is the fourth bandit of level 5. The people of cast.txt themselves (CYP_bandit_07) are only met in saves from before 0.7.6."""
import random,re,struct
import tes3
LEVELS=(1,3,5,7,10,13,17,21,26,32);EACH=8
ROLES={'bandit':(1,21),'marauder':(3,26),'necromancer':(3,32),'conjurer':(1,26),'vampire':(5,32),'cultist':(1,26)} # the lowest and the highest level
ARMOR={1:12,3:25,5:40,7:55,10:75,13:100,17:130,21:170,26:220,32:999} # the ratings of all pieces together
WORTH={1:60,3:60,5:80,7:120,10:200,13:400,17:800,21:2000,26:6000,32:20000} # no single piece is dearer
PLAIN=10 # from this level on things may be enchanted
I={} # lower-case ID -> kind, worth, rating or weapon type, enchanted
def load():
    for f in tes3.FILES:
        for t,s in tes3.load(f,('ARMO','WEAP','CLOT')):
            g=dict(reversed(s));i=tes3.z(g['NAME']).lower()
            if t=='ARMO':_,_,v,_,_,r=struct.unpack_from('<Ifiiii',g['AODT'])
            elif t=='WEAP':_,v,r=struct.unpack_from('<fih',g['WPDT'])
            else:v,r=struct.unpack_from('<H',g['CTDT'],8)[0],0
            I[i]=(t,v,r,'ENAM' in g,bool(tes3.z(g.get('SCRI',b''))),f)
SPARE={0:'dagger',1:'saber',2:'claymore',3:'club',4:'warhammer',5:'staff',6:'spear',7:'war axe',8:'battle axe'}
def spare(kind,metal):
    "A plain weapon of this type, iron or steel, out of Morrowind.esm"
    i=metal+' '+SPARE.get(kind,'');return i if i in I else None
FORTYPE={9:'short bow',10:'steel crossbow',12:'iron arrow',13:'iron bolt'}
MAGE=re.compile('mage|sorc|witch|necro|warlock|heal|priest|conj|battle',re.I)
def outfit(b,level,q):
    "what somebody dressed like b has on at this level: [(how many, ID)]"
    out=[];armed=False;worn=[]
    for t,c in b['s']:
        if t!='NPCO' or re.match(rb'(?i).{4}(pc_|.*key|.*note)',c,re.S):continue
        n,i=struct.unpack_from('<i',c)[0],tes3.z(c[4:]);x=I.get(i.lower())
        if not x:
            if i.lower().startswith('gold'):n=max(1,min(abs(n),5*level+10))
            out.append((n,i));continue
        t2,v,r,e,_,_=x
        if t2=='CLOT':
            if not e or level>=PLAIN:out.append((n,i))
        elif t2=='ARMO':worn.append((r,i,v,e,n))
        else:
            if v>WORTH[level] or e and level<PLAIN:
                i=FORTYPE.get(r) or spare(r,'iron' if level<7 else 'steel')
                if r==11 or not i:continue
            out.append((n,i));armed|=r<11
    have=0
    for r,i,v,e,n in sorted(worn): # the lightest pieces first, until it is enough for this level
        if v<=WORTH[level]*1.5 and have+r<=ARMOR[level] and(not e or level>=PLAIN):out.append((n,i));have+=r
    if not armed and not MAGE.search(b['cls']) or not any(I.get(i.lower(),('',))[0]=='WEAP' for _,i in out):out.append((1,spare(q.choice((0,1,3,7)),'iron' if level<7 else 'steel')))
    return out
def levels(role):lo,hi=ROLES[role];return [l for l in LEVELS if lo<=l<=hi]
def records(cast,donor,pool,group):
    "The records of all of them. cast: lines of cast.txt; pool: people of Project Cyrodiil who may lend their clothes"
    load();out=[];offers={} # with that flag the game also takes services from the class, and no bandit keeps a shop: 'Battlemage Service' becomes 'Battlemage'
    for f in tes3.FILES:
        for t,s in tes3.load(f,('CLAS',)):g=dict(reversed(s));offers[tes3.z(g['NAME'])]=struct.unpack_from('<I',g['CLDT'],56)[0]
    low={k.lower():k for k in offers};CLASS={}
    for p in [*pool,*donor.values()]:
        c=low[p['cls'].lower()];plain=low.get(re.sub(' service$','',c.lower()),c);CLASS[c.lower()]=plain if not offers[plain] else 'Mage' if MAGE.search(c) else 'Warrior'
    assert not any(offers[c] for c in CLASS.values()),'a class with services'
    for role in ROLES:
        people=[l.split('|') for l in cast if re.match('CYP_%s_\\d+\\|'%role,l)];mage=role in('necromancer','conjurer')
        for level in levels(role):
            for k in range(EACH):
                i='CYP_%s_L%02d_%d'%(role,level,k);q=random.Random(i);_,name,a,b,_=people[(k*len(people)//EACH+LEVELS.index(level))%len(people)];a=donor[a];g=a['g'];beast=lambda p:group(p['race']) in('Argonian','Khajiit')
                l=[p for p in pool if p['sex']==a['sex'] and(group(p['race'])==group(a['race']) if beast(a) else not beast(p)) and bool(MAGE.search(p['cls']))==mage and(mage or re.search('warrior|rogue|archer|knight|barbarian|scout|crusader|agent|thief|hunter|guard',p['cls'],re.I))] or [donor[b]]
                b=q.choice(sorted(l,key=lambda p:p['id']));flag=struct.unpack('<I',g['FLAG'])[0]|0x10;ai=bytearray(b['g']['AIDT']);ai[2]=90;ai[3]=min(ai[3],20);ai[8:12]=bytes(4)
                s=[('NAME',i.encode()+b'\0')]+([('MODL',g['MODL'])] if 'MODL' in g else [])+[('FNAM',name.encode('cp1252')+b'\0'),('RNAM',g['RNAM']),('CNAM',CLASS[b['cls'].lower()].encode()+b'\0'),('ANAM',b'\0'),('BNAM',g['BNAM']),('KNAM',g['KNAM']),
                 ('NPDT',struct.pack('<hBBB3xi',level,50,0,0,5*level)),('FLAG',struct.pack('<I',flag))]
                s+=[('NPCO',struct.pack('<i32s',n,x.encode('cp1252'))) for n,x in outfit(b,level,q)]
                if level>=13:s+=[(t,c) for t,c in b['s'] if t=='NPCS']
                out.append(tes3.rec('NPC_',s+[('AIDT',bytes(ai)),('AI_W',struct.pack('<hhB8sB',256,5,0,bytes([60,20,10,0,0,0,0,0]),1))]))
    return out
def lua(folder):
    with open(folder+'/foes.lua','w',encoding='utf8',newline='\n') as f:
        f.write('-- generated by tools/foes.py: the levels at which each kind of human enemy exists, and how many different ones there are at each\nreturn{each=%d,\n'%EACH+''.join('%s={%s},\n'%(r,','.join(map(str,levels(r)))) for r in ROLES)+'}\n')
def health(stats,cls_bonus=5):
    "Project Cyrodiil's corpses have no health at all; somebody made from one gets what the game would give a fighter of that level"
    if len(stats)!=52 or struct.unpack_from('<H',stats,38)[0]:return stats
    b=bytearray(stats);lv=max(1,struct.unpack_from('<h',b)[0]);struct.pack_into('<H',b,38,(b[2]+b[7])//2+cls_bonus*(lv-1));return bytes(b)
