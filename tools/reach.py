"""Which worlds and interiors belong to Cyrodiil, and which base records they need. Shared by build_trees.py (what is written) and build_npcs.py (who lives there)."""
import struct,re,collections,math
import tes4
from tes4 import z
TAM=0x3c
# Real places that quests lead to, kept without people (decided by the user). The first two can be walked into; the Painted World has no open
# entrance and is there for modders to build a quest around.
QUEST=('PalePassWorld','MS37World','MS14World') # Pale Pass, Frostfire Glade, the Painted World
def reach(R,HID):
    "(interiors, worlds) that can be reached on foot from Cyrodiil through visible doors, and the same two with the quest places added."
    W={r.id:r.d() for r in R if r.type=='WRLD'};wn={i:z(w[b'EDID']) for i,w in W.items()}
    kids={i for i,w in W.items() if w.get(b'WNAM')==struct.pack('<I',TAM) and not re.search('MQ16|E3|Empty|TGTemple',wn[i])}
    quest={i for i in W if wn[i] in QUEST};assert len(quest)==len(QUEST)
    ref={r.id:r for r in R if r.type in('REFR','ACHR','ACRE')};cn={r.id:z(r.d().get(b'EDID',b'\0')) for r in R if r.type=='CELL'}
    link=collections.defaultdict(set);node=lambda r:('w',r.world) if r.world else ('c',r.cell)
    for r in ref.values():
        if r.type=='REFR' and r.id not in HID and b'XTEL' in r.d():
            t=ref.get(struct.unpack_from('<I',r.d()[b'XTEL'])[0])
            if t:link[node(r)].add(node(t))
    def walk(start,allowed):
        seen={('w',w) for w in start};todo=list(seen)
        while todo:
            for n in link[todo.pop()]:
                if n in seen or (n[0]=='w' and n[1] not in allowed) or (n[0]=='c' and re.match('SE[A-Z0-9]|Oblivion|Test',cn[n[1]])):continue
                seen.add(n);todo.append(n)
        return {n[1] for n in seen if n[0]=='c'},{n[1] for n in seen if n[0]=='w'}
    return *walk({TAM},kids),*walk({TAM}|quest,kids|quest)
def shams(refs,B,mesh,at=lambda r:struct.unpack_from('<3f',r.d()[b'DATA'])):
    """Doors that lead nowhere and cannot swing: shams, pieces of a long ladder, trap doors above one -> (the real doors they belong to, is it something to climb).
    refs: placed objects; mesh: reads a model; at: where an object stands."""
    u=lambda b:struct.unpack_from('<I',b)[0];swings={};real=collections.defaultdict(list);out={};node=lambda r:r.world or r.cell
    gates=[(r,B[u(r.d()[b'NAME'])]) for r in refs if r.type=='REFR' and u(r.d()[b'NAME']) in B and B[u(r.d()[b'NAME'])].type=='DOOR']
    model=lambda b:z(b.d().get(b'MODL',b'')).lower().replace('/','\\');climb=lambda b:re.search('ladder|trap ?door',z(b.d()[b'EDID'])+model(b),re.I) is not None
    for r,b in gates:
        if b'XTEL' in r.d():real[node(r)].append((r.id,at(r),climb(b)))
    for r,b in gates:
        m=model(b)
        if b'XTEL' in r.d() or re.search('displaycase|kennel',m):continue
        if m not in swings:q=mesh(m);swings[m]=q is None or b'NiControllerSequence' in q
        if swings[m]:continue
        p=at(r);out[r.id]=(sorted(i for i,t,c in real[node(r)] if math.dist(p,t)<45 or c and climb(b) and r.world is None and math.dist(p[:2],t[:2])<130),climb(b))
    return out
# Form IDs inside records: subrecord -> (offset of the first, distance to the next; 0 = only one)
F1=(0,0);LV={b'LVLO':(4,0)};SP={b'SPLO':F1};EN={b'ENAM':F1}
LINKS={'REFR':{k:F1 for k in(b'NAME',b'XOWN',b'XGLB')}|{b'XLOC':(4,0)},'CELL':{k:F1 for k in(b'XCCM',b'XCWT',b'XOWN',b'XGLB')}|{b'XCLR':(0,4)},'WRLD':{b'CNAM':F1,b'NAM2':F1,b'WNAM':F1},
 'LAND':{b'ATXT':F1,b'BTXT':F1,b'VTEX':(0,4)},'LTEX':{b'GNAM':F1},'ACTI':{b'SNAM':F1},'DOOR':{k:F1 for k in(b'SNAM',b'ANAM',b'BNAM')},'CONT':{k:F1 for k in(b'CNTO',b'SNAM',b'QNAM')},
 'LIGH':{b'SNAM':F1},'FLOR':{b'PFIG':F1},'WEAP':EN,'ARMO':EN,'CLOT':EN,'AMMO':EN,'BOOK':EN,'LVLI':LV,'LVSP':LV,'LVLC':LV|{b'TNAM':F1},'BSGN':SP,
 'NPC_':{k:F1 for k in(b'CNAM',b'RNAM',b'HNAM',b'ENAM',b'INAM',b'SNAM',b'SPLO',b'CNTO')},'CREA':{k:F1 for k in(b'CSCR',b'CSDI',b'INAM',b'SNAM',b'SPLO',b'CNTO')},
 'RACE':{b'DNAM':(0,4),b'ENAM':(0,4),b'HNAM':(0,4),b'VNAM':(0,4),b'XNAM':F1,b'SPLO':F1},'FACT':{b'XNAM':F1},'WATR':{b'SNAM':F1,b'GNAM':(0,4)},'CLMT':{b'WLST':(0,8)},'WTHR':{b'SNAM':F1},
 'REGN':{b'RDSD':(0,12),b'RDWT':(0,8),b'RDGS':(0,8),b'RDOT':(0,52),b'WNAM':F1},'MGEF':{b'DATA':(0,4)}}
def links(r):
    t=LINKS.get(r.type)
    if t:
        for a,b in tes4.subs(r.data()):
            if a in t:
                o,n=t[a]
                for i in range(o,len(b)-3,n) if n else (o,) if len(b)>=o+4 else ():yield struct.unpack_from('<I',b,i)[0]
RULES=('GMST','GLOB','MGEF','SKIL') # game rules, needed whatever is placed
PLACES=('REFR','ACHR','ACRE','LAND','PGRD','ROAD','CELL','WRLD')
def needed(R,B,roots):
    "Every base record that the given records need, directly or through others. Worlds, cells and what stands in them are not followed."
    seen=set();todo=list(roots)+[r for r in R if r.type in RULES]
    seen.update(r.id for r in todo)
    while todo:
        for i in links(todo.pop()):
            t=B.get(i)
            if t and i not in seen and t.type not in PLACES:seen.add(i);todo.append(t)
    return seen
