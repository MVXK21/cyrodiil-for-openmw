"""Doors that only one of Oblivion's quests would open. They have a lock of level 100, and no key, or one that nobody can get. There are no quests here,
so without this file 58 places stayed shut for ever. Used by build_items.py; tests/closed.py looks for places that nobody can enter.
Numbers are the last six digits of Oblivion form IDs. Shop chests, display cases and doors whose key can be had keep their locks."""
ids=lambda s:{int(x,16) for x in s.split()}
OPEN=ids("""
02c406 02c407 02c408 02c40a 02c40b 02c40c  000db6 031494 000bd9 037b4b
01de2d 01de2e 02a255 02a256  0191c8
048995 0151db 01752d 0174fb 017529 017581 092e65 0b12a5 049cb0 0c9ec9
00274c 022865 038ed9 03cd66 0494f2 04b754 04d2b7 060352 083104 084f63 085628 09d279 0c8538 0cd547
091bc1 0a701b 027315 027359  01fc44 017753 0222a4 02282e 03f1b0 03f1b3
""") # Arcane University, Cloud Ruler Temple / chapels of Chorrol and Kvatch, well in Cheydinhal / caves, forts, ruins / doors inside of such places / Arena, first dungeon
PICK=ids("""
04ec68 030210 091c20 0c6523 027fad 02ac78 02be5d 0092be  00c155 0353d7 0926f8
03db44 032f6a 03db4a  02c6e6 02c6e7  083917 08522b 03ac57 0b98af
""") # houses / ships / Blackwood Company / Weynon House / prison, palace: private, so still locked, but within reach of a decent thief
LEVEL=50
SEALED=ids("""
032b43 04f7af 04f7b0 04f7d7 0943b2 0943b3 0943b4 094694 094697 094698 0a701a 091bc6 04f28d 01760f
""") # there is no floor behind these: whoever picked the lock could walk out of the world
PASS={0x01f873:0x0c9ec9} # the portal one sees in the Dagon Shrine -> the real one, buried 700 below it
def ease(LOCK,STILL,refs):
    "Changes the two tables of build_items.py."
    gone=[i for i in(*OPEN,*PICK,*SEALED,*PASS,*PASS.values()) if i not in refs]
    if gone:raise SystemExit('locks.py: no such doors '+' '.join('%06x'%i for i in sorted(gone)))
    for i in OPEN|SEALED|set(PASS):LOCK.pop(i,None)
    for i in PICK:
        if i in LOCK:LOCK[i]=(min(LEVEL,LOCK[i][0]),*LOCK[i][1:])
    for i in SEALED:STILL[i]=('',0)
    for i,t in PASS.items():STILL[i]=('%06x'%t,0)
