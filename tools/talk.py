"""Dialogue for the people of Cyrodiil, from data/talk.txt (which explains how it is written). Used by build_npcs.py.
Everybody belongs to a "faction" named after their home, CYP_home_Leyawiin and so on. It means nothing in the game and players do not see it; it is
how dialogue knows who is who, for us and for other mods. Rank 1 teaches a skill, rank 2 keeps a shop."""
import struct,hashlib,collections,re
import tes3,config
EAST=('ImperialCity','Leyawiin','Bravil','Cheydinhal','Nibenay');WEST=('Chorrol','Skingrad','Kvatch','Anvil','Colovia');HOMES=(*EAST,*WEST,'Bruma')
GROUP={'all':HOMES,'east':EAST,'west':WEST,**{h:(h,) for h in HOMES}}
CITY={'ImperialCity':'the Imperial City','Anvil':'Anvil'};GREETING='Greeting 7' # after crime, sickness and quests, before Morrowind's small talk
Z=lambda s:s.encode('cp1252')+b'\0'
def faction(home):return 'CYP_home_'+home
def read():
    "topic -> [(homes, flags, class, person, text)]"
    T=collections.OrderedDict();cur=None
    for n,l in enumerate(open(config.DATA+'/talk.txt',encoding='utf8').read().splitlines(),1):
        if not l.strip() or l.startswith(';'):continue
        if l.startswith('== '):cur=T.setdefault(l[3:].strip(),[]);continue
        m=re.fullmatch(r'\[([^\]]+)\] (.+)',l)
        if not m or cur is None or len(m[2])>500:raise SystemExit('data/talk.txt, line %d: cannot use this'%n)
        homes,flags,cls,who=[],set(),None,None
        for w in m[1].split():
            if w.startswith('class:'):cls=w[6:]
            elif w.startswith('id:'):who=w[3:]
            elif w in('first','merchant','trainer','cross'):flags.add(w)
            else:
                for h in w.split(','):
                    if h not in GROUP:raise SystemExit('data/talk.txt, line %d: who is "%s"?'%(n,h))
                    homes+=GROUP[h]
        cur.append((tuple(homes),frozenset(flags),cls,who,m[2]))
    return T
def names(l):return l[0] if len(l)==1 else ', '.join(l[:-1])+' or '+l[-1]
def directory(shops):
    "home -> (text about shops, text about taverns). shops: [(home, name of the place, services)]"
    KINDS=(1,2,4,8,0x10,0x80,0x100,0x400,0x2000);all_=lambda f:sum(bool(f&k) for k in KINDS)>4;magic=lambda f:f&0x1800
    WHAT=(('For weapons and armor, try',lambda f:f&3 and not all_(f) and not magic(f)),('Potions and herbs you get at',lambda f:f&0x100 and not all_(f)),('Books are sold at',lambda f:f&8 and not all_(f) and not magic(f)),
     ('For clothes, go to',lambda f:f&4 and not f&3),('For spells and enchanted things, ask at',lambda f:magic(f) and not all_(f)),('For a bit of everything, try',all_))
    o={}
    for h in HOMES:
        here=sorted({(n,f) for a,n,f in shops if a==h});inn=lambda f:f&0x2010==0x2010 and not f&0x10b;used=set();t=[]
        for words,fits in WHAT: # a guild may be named for potions and for spells, a shop once
            l=[n for n in sorted({n for n,f in here if fits(f) and not inn(f)},key=lambda n:(n.startswith('the '),n)) if n not in used][:3];used|={n for n in l if not n.startswith('the ')}
            if l:t.append(words+' '+names(l)+'.')
        d=sorted({n for n,f in here if inn(f)})[:4]
        o[h]=(' '.join(t) or 'There is no proper shop here.','For a meal and something to drink, try '+names(d)+'.' if d else 'There is no tavern here worth the name. You will have to eat what you carry.')
    return o
def build(shops):
    "The records: homes and lines."
    R=[];D=directory(shops)
    for h in HOMES:
        R.append(tes3.rec('FACT',[('NAME',Z(faction(h))),('FNAM',Z({'ImperialCity':'Imperial City'}.get(h,h)))]+[('RNAM',n.encode().ljust(32,b'\0')) for n in('Resident','Teacher','Shopkeeper')]+[('FADT',bytes(208)+struct.pack('<7i',*[-1]*7)+struct.pack('<i',1))]))
    exists={}
    for f in tes3.FILES:
        for t,s in tes3.load(f,('DIAL',)):exists[tes3.z(s[0][1]).lower()]=tes3.z(s[0][1])
    count=0
    for topic,L in read().items():
        pool=topic.endswith(' *');topic=topic.rstrip(' *');greet=topic=='greeting';name=GREETING if greet else exists.get(topic.lower(),topic);kind=2 if greet else 0
        if greet and name.lower() not in exists:raise SystemExit('no '+name)
        turns=collections.OrderedDict();done=set() # (home, flags, class, person) -> the lines that take turns
        for homes,flags,cls,who,text in L:
            free=[h for h in homes or (None,) if (h,flags,cls,who) not in done]
            if not free:raise SystemExit('data/talk.txt: nobody can ever say this, others come first: '+text)
            for h in free:turns.setdefault((h,flags,cls,who),[]).append(text)
            nxt=L.index((homes,flags,cls,who,text))+1
            if not pool and (nxt==len(L) or L[nxt][:4]!=(homes,flags,cls,who)):done|={(h,flags,cls,who) for h in free}
        R.append(tes3.rec('DIAL',[('NAME',Z(name)),('DATA',bytes([kind]))]));prev=''
        for (h,flags,cls,who),turn in sorted(turns.items(),key=lambda t:(t[0][3] is None,t[0][2] is None,not t[0][1]-{'first','cross'},'cross' in t[0][1],'first' not in t[0][1],-('merchant' in t[0][1]))):
            for k,text in enumerate(turn,1):
                if h:text=text.replace('%SHOPS%',D[h][0]).replace('%TAVERNS%',D[h][1])
                id_=str(int(hashlib.sha1('|'.join((topic,str(h),str(sorted(flags)),str(cls),str(who),turn[k-1])).encode()).hexdigest()[:15],16));rank=2 if 'merchant' in flags else 1 if 'trainer' in flags else -1
                s=[('INAM',Z(id_)),('PNAM',Z(prev)),('NNAM',b'\0'),('DATA',struct.pack('<iibbbb',kind,30 if greet and 'cross' not in flags and not who else 0,rank,-1,-1,0))];prev=id_
                if who:s.append(('ONAM',Z(who)))
                if cls:s.append(('CNAM',Z(cls)))
                if h:s.append(('FNAM',Z(faction(h))))
                s.append(('NAME',text.encode('cp1252')));c=0
                if 'first' in flags:s+=[('SCVR',b'01630'),('INTV',struct.pack('<i',0))];c=1
                if k<len(turn):s+=[('SCVR',b'%d2sX4Random100'%c),('INTV',struct.pack('<i',100*k//len(turn)))]
                R.append(tes3.rec('INFO',s));count+=1
    return R,count
