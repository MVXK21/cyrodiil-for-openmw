"""Who belongs to which guild, as a mark that dialogue can ask for (user, 1 January 2027): for other mods, and for the jobs to come.
A person of Morrowind can only be in one faction, and ours are in that of their home (talk.py). So the mark is a local variable: each member runs a small script that
declares it and sets it to 1. A line of dialogue asks for "Local CYP_mages = 1". It changes nothing else about them.
Members are whom Oblivion lists in the guild, whatever they do there; for the mages also the people in the halls and the university who wear the robes."""
import struct,collections
import tes3,tes4
# guild -> Oblivion's factions. The guards of the cities are soldiers of the Legion here (build_npcs.py), so their captains are too; only Anvil has guards of its own
GUILDS={'mages':('MagesGuild',),'fighters':('FightersGuild',),
 'legion':('ImperialLegion','ImperialWatch','BravilGuards','BrumaGuardFaction','CheydinhalGuardFaction','ChorrolGuardFaction','KvatchGuards','LeyawiinGuards','SkingradGuardFaction'),
 'temple':('NineDivines',),'moth':('MothPriests',)}
BY_HAND={'CYP_Ocato':None,    # a mage in Oblivion's list, but he speaks as High Chancellor
 'CYP_Martin':'temple'}       # the priest in Kvatch, whom Oblivion lists only among the survivors
def variable(g):return 'CYP_'+g
def name(g):return 'CYP_mark_'+g
def script(g):return name(g).encode()+b'\0'
def members(spawn,ref,base,peaceful,robes):
    "person -> guild"
    faction={r.id:tes4.z(r.d()[b'EDID']) for r in base.values() if r.type=='FACT'};out={}
    if bad:={f for l in GUILDS.values() for f in l}-set(faction.values()):raise SystemExit('Oblivion has no such factions: '+', '.join(sorted(bad)))
    for l in spawn:
        place,i=l.split('|')[:2]
        if i not in peaceful or '/' in place:continue
        npc=base[struct.unpack('<I',ref[int(place,16)].d()[b'NAME'])[0]]
        mine={faction.get(struct.unpack('<I',b[:4])[0]) for a,b in tes4.subs(npc.data()) if a==b'SNAM'}
        for g,fs in GUILDS.items():
            if mine&set(fs):out.setdefault(i,g);break
    for i in robes:out.setdefault(i,'mages')
    for i,g in BY_HAND.items():
        if i not in peaceful:raise SystemExit('guilds.py names '+i+', who does not exist')
        out.pop(i,None)
        if g:out[i]=g
    return out
def records():
    "the scripts"
    out=[]
    for g in GUILDS:
        v=variable(g);text='\r\n'.join(['begin '+name(g),'; This person belongs to this guild. Dialogue can ask for it: Local %s = 1'%v,'short '+v,'set %s to 1'%v,'end'])
        out.append(tes3.rec('SCPT',[('SCHD',struct.pack('<32s5I',name(g).encode(),1,0,0,0,len(v)+1)),('SCVR',v.encode()+b'\0'),('SCTX',text.encode())]))
    return out
