"""Names for the interiors, the way Morrowind does it: "Bruma, Olav's Tap and Tack". Oblivion has eight places called only "Chapel Hall", and an internal
name like BrumaOlavsTapAndTack for each, which many OpenMW mods show to the player. Both become the same proper name here."""
import re,collections,struct
from tes4 import z
CITY={'Leyawiin':'Leyawiin','Bruma':'Bruma','Bravil':'Bravil','Anvil':'City of Anvil','Cheydinhal':'Cheydinhal','Skingrad':'Skingrad','Chorrol':'Chorrol','Kvatch':'Kvatch','IC':'Imperial City'} # Project Cyrodiil has its own Anvil
FIX={"Faregyl's Interior":'Faregyl Inn'}
def names(interiors,refs,worlds,taken):
    "interiors: CELL records, worlds: number -> editor ID, taken: names that exist in Morrowind, Tamriel Data and Project Cyrodiil. Returns number -> name."
    city=lambda e:next((c for c in CITY if e.startswith(c) and (c!='IC' or e[2:3].isupper())),None)
    near=collections.defaultdict(list);home={w:w for w in worlds if w!=0x3c}
    for r in refs.values():
        d=r.d()
        if b'XTEL' in d and (t:=refs.get(struct.unpack('<I',d[b'XTEL'][:4])[0])):near[r.world or r.cell].append(t.world or t.cell)
    todo=collections.deque(sorted(home))
    while todo:
        a=todo.popleft()
        for b in sorted(near[a]):
            if b not in home and b not in worlds:home[b]=home[a];todo.append(b)
    o={};used=collections.Counter(taken)
    for r in sorted(interiors,key=lambda r:r.id):
        e=z(r.d()[b'EDID']);n=re.sub(' +',' ',z(r.d().get(b'FULL',b''))).strip();n=re.sub(' Interior$','',FIX.get(n,n)) or e
        c=city(worlds.get(home.get(r.id),'')) or city(e);p=CITY.get(c,'')
        if e.startswith('ICWaterfront'):p='Imperial City Waterfront'
        if p and c not in n and p not in n:n=p+', '+n
        used[n.lower()]+=1;k=used[n.lower()]
        while k>1: # another one of the same name
            m='%s %s'%(n,('II','III','IV','V','VI','VII','VIII','IX')[k-2]);used[m.lower()]+=1
            if used[m.lower()]==1:n=m;break
            k+=1
        o[r.id]=n
    return o
