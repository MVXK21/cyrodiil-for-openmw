"""Dialogue for the people of Cyrodiil, from data/talk.txt (which explains how it is written). Used by build_npcs.py.
Everybody belongs to a "faction" named after their home, CYP_home_Leyawiin and so on. It means nothing in the game and players do not see it; it is
how dialogue knows who is who, for us and for other mods. Rank 1 teaches a skill, rank 2 keeps a shop."""
import struct,hashlib,collections,re
import tes3,config
EAST=('ImperialCity','Leyawiin','Bravil','Cheydinhal','Nibenay');WEST=('Chorrol','Skingrad','Kvatch','Anvil','Colovia');HOMES=(*EAST,*WEST,'Bruma')
GROUP={'all':HOMES,'east':EAST,'west':WEST,**{h:(h,) for h in HOMES}}
CITY={'ImperialCity':'the Imperial City','Anvil':'Anvil'};GREETING='Greeting 7' # after crime, sickness and quests, before Morrowind's small talk
Z=lambda s:s.encode('cp1252')+b'\0'
HERE='CYP_here' # a global that travel.lua sets to 1 while the player is in Cyrodiil
DEAD='CYP_emperor_dead' # a global that council.lua sets when the Emperor has died: 1 at once, 2 after a day, 3 after three, 4 after five, 5 after fourteen
ALIVE='\1' # mark before a line that speaks of him as living
def knows(home,cls,who):
    "From which of these stages on somebody has heard of it"
    if who=='CYP_Ocato' or cls=='CYP_councilor':return 1
    if home=='ImperialCity' or who and 'captain' in who:return 2
    return 5 if home in('Nibenay','Colovia') else 4
def when_dead(flags,home,cls,who):
    "dead:3-4 -> dead:3:4, but nobody knows it earlier than they can. None: never"
    d=next((f for f in flags if f.startswith('dead')),None)
    if not d:return flags
    a,_,b=d[5:].partition('-');lo=max(int(a or 1),knows(home,cls,who));hi=int(b or 5);return flags-{d}|{'dead:%d:%d'%(lo,hi)} if lo<=hi else None
PRICE=10 # for a room, as in Morrowind
LETS=1<<30 # mark for an innkeeper with rooms, next to the services
def room(who):return ('CYP_room_'+who[4:])[:31]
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
            elif w in('first','merchant','trainer','cross','guards','guide','innkeeper','paid','yes','poor','no','alive','half') or re.fullmatch(r'dead(:[1-5](-[1-5])?)?',w):flags.add(w)
            else:
                for h in w.split(','):
                    if h not in GROUP:raise SystemExit('data/talk.txt, line %d: who is "%s"?'%(n,h))
                    homes+=GROUP[h]
        if not homes and not who and not flags&{'guards','guide','innkeeper'}:raise SystemExit('data/talk.txt, line %d: people all over Morrowind would say this too. Write "all"'%n)
        if 'half' in flags and not any(f.startswith('dead') for f in flags):raise SystemExit('data/talk.txt, line %d: half goes with dead'%n)
        cur.append((tuple(homes),frozenset(flags-{'alive'}),cls,who,ALIVE*('alive' in flags)+m[2]))
    return T
def dead(flags):
    "(from stage, to stage) of a line that is only said after the Emperor's death"
    return next((tuple(map(int,f.split(':')[1:])) for f in flags if f.startswith('dead')),(0,0))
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
        b=sorted({n for n,f in here if f&LETS})[:4]
        o[h]=(' '.join(t) or 'There is no proper shop here.','For a meal and something to drink, try '+names(d)+'.'+(' If you want to rent a room, ask at '+names(b)+'.' if b else '') if d else 'There is no tavern here worth the name. You will have to eat what you carry.')
    return o
def quiet():
    """Nobody in Cyrodiil calls anybody an outlander: that is a word of Morrowind (user, 29 December). Morrowind and Tamriel Data have a few hundred lines with it that anybody of the right race may say,
    wherever they are. They get one more condition: not while the player is in Cyrodiil. In Morrowind everything stays."""
    L=collections.OrderedDict();kind={}
    for f in tes3.FILES:
        for t,s in tes3.load(f,('DIAL','INFO')):
            d=dict(reversed(s))
            if t=='DIAL':name=tes3.z(d['NAME']);k=d['DATA'][0] if d.get('DATA') else kind.get(name.lower(),(0,0))[1];kind.setdefault(name.lower(),(name,k))
            elif k!=4:L[name.lower(),d['INAM']]=s # a later file may change a line
    R=[];n=0;full=0;last=None;own={t.rstrip(' *').lower() for t,l in read().items() if any(h==HOMES and not f and not c and not w for h,f,c,w,_ in l)}
    for (name,_),s in L.items():
        d=dict(reversed(s))
        if b'outlander' not in d.get('NAME',b'').lower() or 'DELE' in d or any(d.get(x,b'\0').strip(b'\0') for x in('ONAM','ANAM')) or d.get('FNAM',b'\0').strip(b'\0') not in(b'',b'FFFF'):continue
        c=sum(a=='SCVR' for a,_ in s)
        if c>5: # no room for one more
            full+=name not in own;continue # where our people have lines of their own, theirs come first
        at=max(i for i,(a,_) in enumerate(s) if a in('NAME','SNAM','SCVR','INTV','FLTV','QSTN','QSTF','QSTR'))+1
        if name!=last:R.append(tes3.rec('DIAL',[('NAME',Z(kind[name][0])),('DATA',bytes([kind[name][1]]))]));last=name
        R.append(tes3.rec('INFO',s[:at]+[('SCVR',b'%d2sX0'%c+HERE.encode()),('INTV',struct.pack('<i',0))]+s[at:]));n+=1
    if n<200 or full:raise SystemExit('the lines with the word outlander are not those that are known: %d, no room in %d'%(n,full))
    return R,n
def build(shops,guards,guides,innkeepers):
    "The records: homes and lines."
    WHO={'guards':sorted(guards),'guide':sorted(guides),'innkeeper':sorted(innkeepers)}
    R=[tes3.rec('GLOB',[('NAME',Z(g)),('FNAM',b's'),('FLTV',struct.pack('<f',0))]) for g in(HERE,DEAD,*(room(i) for i in WHO['innkeeper']))];D=directory(shops)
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
        L=[(h,f,c,x,t) for h,f,c,w,t in L for x in(next((WHO[k] for k in WHO if k in f),None) or [w])]
        L=[y for n,x in enumerate(L) for y in([x,(HOMES,x[1]-{'guards'},'guard',None,x[4])] if 'guards' in x[1] and (n+1==len(L) or L[n+1][4]!=x[4]) else [x])] # the soldiers of the other cities have a home
        for homes,flags,cls,who,text in L:
            mine={h:f for h in homes or (None,) for f in(when_dead(flags,h,cls,who),) if f is not None};free=[h for h,f in mine.items() if (h,f,cls,who) not in done]
            if not free:raise SystemExit('data/talk.txt: nobody can ever say this, others come first: '+text)
            for h in free:turns.setdefault((h,mine[h],cls,who),[]).append(text)
            nxt=max(i for i,x in enumerate(L) if x[:4]==(homes,flags,cls,who))
            if not pool and L[nxt][4]==text:done|={(h,mine[h],cls,who) for h in free}
        R.append(tes3.rec('DIAL',[('NAME',Z(name)),('DATA',bytes([kind]))]));prev=''
        for (h,flags,cls,who),turn in sorted(turns.items(),key=lambda t:(t[0][3] is None,t[0][3] or '',[k for k,f in enumerate(('paid','yes','poor','no')) if f in t[0][1]] or [9],t[0][2] is None,-dead(t[0][1])[0],not {f for f in t[0][1] if f[:4]!='dead'}-{'first','cross','guards','guide','innkeeper','half'},'cross' in t[0][1],'first' not in t[0][1],-('merchant' in t[0][1]))):
            turn.sort(key=lambda x:x[0]!=ALIVE);lo,hi=dead(flags) # the last line of a turn is the one that always fits
            for k,text in enumerate(turn,1):
                living=text[0]==ALIVE;text=text.lstrip(ALIVE)
                text_=text
                if h:text=text.replace('%SHOPS%',D[h][0]).replace('%TAVERNS%',D[h][1])
                id_=str(int(hashlib.sha1('|'.join((topic,str(h),str(sorted(flags)),str(cls),str(who),text_)).encode()).hexdigest()[:15],16));rank=2 if 'merchant' in flags else 1 if 'trainer' in flags else -1
                s=[('INAM',Z(id_)),('PNAM',Z(prev)),('NNAM',b'\0'),('DATA',struct.pack('<iibbbb',kind,30 if greet and 'cross' not in flags and not who else 0,rank,-1,-1,0))];prev=id_
                if who:s.append(('ONAM',Z(who)))
                if cls:s.append(('CNAM',Z(cls)))
                if h:s.append(('FNAM',Z(faction(h))))
                s.append(('NAME',text.encode('cp1252')));c=0
                if 'first' in flags:s+=[('SCVR',b'01630'),('INTV',struct.pack('<i',0))];c=1
                def when(rule,value):
                    nonlocal c;s.extend([('SCVR',b'%d'%c+rule),('INTV',struct.pack('<i',value))]);c+=1
                then=None
                if 'guards' in flags:when(b'2sX0'+HERE.encode(),1)
                if 'innkeeper' in flags:
                    if 'paid' in flags:when(b'2sX3'+room(who).encode(),1)
                    if flags&{'yes','poor'}:when(b'1500',1)
                    if 'no' in flags:when(b'1500',2)
                    if 'yes' in flags:when(b'5IX3gold_001',PRICE);then='Player->RemoveItem "gold_001" %d\r\nset %s to 1'%(PRICE,room(who))
                    if flags=={'innkeeper'}:then='Choice "Yes, here are %d gold." 1 "No, thank you." 2'%PRICE
                if living:when(b'2sX4'+DEAD.encode(),knows(h,cls,who))
                if lo:when(b'2sX3'+DEAD.encode(),lo)
                if 0<hi<5:when(b'2sX5'+DEAD.encode(),hi)
                if k<len(turn) or 'half' in flags:when(b'2sX4Random100',(40 if 'half' in flags else 100)*k//len(turn))
                if c>5:raise SystemExit('data/talk.txt: too many conditions for: '+text)
                if then:s.append(('BNAM',then.encode('cp1252')))
                R.append(tes3.rec('INFO',s));count+=1
    return R,count
