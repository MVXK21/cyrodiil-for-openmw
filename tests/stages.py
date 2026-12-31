"""What do our people say after the Emperor's death? python tests/stages.py looks at every line of ours for every kind of person at every stage (0: he lives) and complains when somebody speaks of him as living
although they know better, mourns him too early, or has nothing left to say in a topic they had an answer for. With a word (python tests/stages.py cyp_ocato) it prints all that this person may say."""
import sys,struct,collections;sys.dont_write_bytecode=True;sys.path[:0]=['tools']
import tes3,talk;z=tes3.z;F='Cyrodiil/CyrodiilNPCs.omwaddon';T=collections.OrderedDict();P=[]
OP={'0':lambda a,b:a==b,'3':lambda a,b:a>=b,'4':lambda a,b:a<b,'5':lambda a,b:a<=b}
for t,s in tes3.load(F,('DIAL','INFO','NPC_')):
    g=dict(reversed(s))
    if t=='NPC_':P.append((z(g['NAME']),z(g.get('ANAM',b'')),z(g['CNAM']).lower(),g['NPDT'][46 if len(g['NPDT'])==52 else 4]))
    elif t=='DIAL':cur=T.setdefault(z(g['NAME']),[])
    elif 'QUIET' not in g:
        c=[(b[5:].decode().lower(),chr(b[4]),struct.unpack('<i',v[1])[0]) if b[1:2]==b'2' else (b[1:].decode(),'?',0) for (a,b),v in zip(s,s[1:]) if a=='SCVR' and v[0]=='INTV']
        cur.append((z(g.get('ONAM',b'')).lower(),z(g.get('FNAM',b'')),z(g.get('CNAM',b'')).lower(),struct.unpack_from('<b',g['DATA'],8)[0],c,g['NAME'].decode('cp1252').rstrip('\0')))
marks=[l[4] for L in talk.read().values() for l in L];LIVE={x[1:] for x in marks if x[0]==talk.ALIVE};DEAD={l[4] for L in talk.read().values() for l in L if any(f.startswith('dead') for f in l[1])}
ours={x.lstrip(talk.ALIVE) for x in marks};fits=lambda s:lambda n,op,v:n!='cyp_emperor_dead' or OP[op](s,v)
def says(p,k,s): # every line that may come, given luck: up to the first that always fits
    o=[]
    for who,home,cls,rank,c,text in T[k]:
        if text not in ours and '%' not in text and not home and not who and not cls:continue # Morrowind's
        if who and who!=p[0].lower() or home and home!=p[1] or cls and cls!=p[2] or rank>p[3] or not all(fits(s)(*x) for x in c):continue
        o.append(text)
        if not [x for x in c if x[0]!='cyp_emperor_dead']:break
    return o
if len(sys.argv)>1:
    p=next(p for p in P if p[0].lower()==sys.argv[1].lower())
    for k in T:
        for s in range(6):
            o=says(p,k,s)
            if o and (s==0 or o!=says(p,k,s-1)):print('\n%s, stage %d'%(k,s));[print('   ',x) for x in o]
    raise SystemExit
kinds={};[kinds.setdefault((p[1],p[2] if any(l[2]==p[2] for L in T.values() for l in L) else '',p[3],p[0] if any(l[0]==p[0].lower() for L in T.values() for l in L) else ''),p) for p in P];bad=0;n=0
for (home,cls,rank,who),p in kinds.items():
    if p[0]=='CYP_EmperorUriel':continue
    know=talk.knows(home[9:],{'cyp_councilor':'CYP_councilor'}.get(cls,cls),who or None) if home else 4
    for k in T:
        was=says(p,k,0)
        for s in range(6):
            o=says(p,k,s);n+=1;w=[x for x in o if x in (LIVE if s>=know else DEAD)]+(['nothing left'] if was and not o else [])
            if w:bad+=1;print('BAD' if bad<30 else '',p,k,s,w[0][:90])
heard={x for L in T.values() for l in L for x in [l[5]]};print('kinds of people',len(kinds),'looked at',n,'wrong',bad,'lines after his death',len(DEAD),'about him living',len(LIVE),'not in the plugin',len({x for x in DEAD|LIVE if '%SH' not in x and x not in heard}))
