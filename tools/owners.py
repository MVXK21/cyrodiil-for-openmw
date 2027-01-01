"""Whose things are whose. Oblivion mostly names the owner once for a whole room, OpenMW only looks at the single thing. So build_items.py works out who owns what, and open_cities.py, which writes the
world for the last time, puts a mark of ownership on every item, chest and bed that belongs to somebody: then OpenMW shows the red frame. It also gives owners to inns, halls and homes that Oblivion
left without one, or whose owner does not live here. What lies in the open country, in caves, ruins, camps and abandoned places belongs to nobody."""
import json,re,struct
import tes4,config
from tes4 import z
FILE=config.WORK+'/owned.json'
_watch=lambda city:['cyp_guard_%s_%s'%(city.lower(),k) for k in('sc_ms','sc_fs','sc_mw','sc_fw','gst_ms','gst_fs','gst_mw','gst_fw','cha_mw','cha_fw')]
# name of the room, from its start -> who it belongs to: our people, or the soldiers of a city, who keep an eye on empty houses
ROOMS=[(r"Chorrol, Francois Motierre's",['cyp_francoismotierre','cyp_hideshisheart']),(r'Skingrad, Two Sisters Lodge',['cyp_moggramogakh']),(r'Skingrad, West Weald Inn',['cyp_erinajeranus']),
 (r"Skingrad, Glarthir's",_watch('Skingrad')),(r'Skingrad, Summitmist Manor',_watch('Skingrad')),(r"Bruma, J'Ghasta's|Bruma, Secret Training",_watch('Bruma')),
 (r'The Temple of The Moth Halls',['cyp_tg08mothpriestbossfemale01','cyp_tg08mothpriestmale01','cyp_tg08mothpriestmale02','cyp_tg08mothpriestfemale01','cyp_tg08mothpriestfemale02']),
 (r'Leyawiin, Mages Guild 2nd Floor East',['cyp_dagail','cyp_agata','cyp_alvesuvenim','cyp_kalthar','cyp_sdrassa']),(r"Imperial City, Ra'jhan's",['cyp_rajhan']),(r"Imperial City, S'rathad's",['cyp_srathad']),
 (r'Imperial City Waterfront, The Bloated Float',['cyp_ormil']),(r"Satha Dalvilu's House|Nivan Dalvilu's House",['cyp_sathadalvilu']),(r'White Stallion Lodge',_watch('Leyawiin')),
 (r"Hrol Ulfgar's House",_watch('Nibenay')),(r"Imperial City, Lorkmir's",['cyp_dark06lorkmir']),(r"(Imperial City, )?Roland Jenseric's",_watch('ImperialCity')),
 (r'Imperial City Waterfront, (Waterfront )?Lighthouse',['cyp_velanandus']),(r"Imperial City Waterfront, Jair's Shack",['cyp_jair','cyp_isleiftheopenhanded']),
 (r'Kvatch, Chapel (of Akatosh|Hall)',['cyp_oleta','cyp_berichinian','cyp_martin','cyp_lenkavalus','cyp_guilbertselone','cyp_tierra'])]
def room(name):return next((l for p,l in ROOMS if re.match(p,name)),None)
def known(cast):
    "stops the build if somebody in the list above is not in the cast"
    c={x.lower() for x in cast};bad=sorted({i for _,l in ROOMS for i in l if not i.startswith('cyp_guard_') and i not in c})
    if bad:raise SystemExit('owners.py: these people do not exist: '+', '.join(bad))
def write(marks):json.dump({'%06x'%i:v for i,v in sorted(marks.items())},open(FILE,'w'),indent=0)
def marked():
    "number of the placed thing -> the mark, or 0 to take one off that means nothing here. Beds for rent stay free: the innkeeper lets them (places.lua)"
    M={int(k,16):v for k,v in json.load(open(FILE)).items()};s=open(config.BUILD+'/scripts/cyrodiil/places.lua',encoding='utf8').read();beds={int(b,16) for l in re.findall(r'beds=\{([^}]*)\}',s) for b in re.findall(r"'([0-9a-f]{6})'",l)}
    assert len(beds)>50;return {i:0 if i in beds else v for i,v in M.items()}
def mark(raw,who):
    "a placed thing with this owner"
    r=tes4.Rec();r.flags,r.id=struct.unpack_from('<II',raw,8);r.raw=raw;l=[(a,b) for a,b in tes4.subs(r.data()) if a not in(b'XOWN',b'XRNK',b'XGLB')]
    if who:k=next(k for k,(a,_) in enumerate(l) if a==b'NAME');l.insert(k+1,(b'XOWN',struct.pack('<I',who)))
    b=b''.join(a+struct.pack('<H',len(x))+x for a,x in l);return raw[:4]+struct.pack('<IIII',len(b),r.flags&~0x40000,r.id,struct.unpack_from('<I',raw,16)[0])+b
