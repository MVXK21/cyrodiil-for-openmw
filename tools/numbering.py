"""Permanent record numbers. Other mods refer to records by number, so a number that was in a release is never changed and never given to
something else. The lists in data/numbers/ are append only: the line number is the slot, retired lines stay.

  0x000000-0x7FFFFF  Oblivion's own records, with Oblivion's own numbers
  0x800000-0x80FFFF  objects (STAT): 0x800000 + line in statics.txt (first line 0). The line is the editor ID. Permanent
  0x810000-0x81FFFF  doors that say where they lead: 0x810000 + line in doors.txt. The line is Oblivion's door type and the number of the cell or
                     world behind it. Permanent
  0x900000-0x9FFFFF  cells added to the city worlds, by formula: see cell(). Permanent
  0xA00000-0xCFFFFF  added plants: 0xA00000 + line in plants.txt. Permanent
  0xD00000-0xFFFFFF  grass. NOT permanent: numbered in passing, any change to the planting shifts it

A line in plants.txt names what the plant is, not how it looks: "world x y" for a plant of our own (world = line in worlds.txt, position rounded to
whole units), "world @number" for the copy, in a city world, of the Tamriel tree with that number.
cast.txt and spawns.txt in the same folder list the people and what stands where, see build_npcs.py; travelers.txt lists the people on the roads, see travelers.py.
A build whose planting needs new lines puts the longer lists into work/numbers/. "python build.py accept" makes them part of the release."""
import os
import config
STATIC,DOOR,CELL,PLANT,GRASS,END=0x800000,0x810000,0x900000,0xA00000,0xD00000,0x1000000
DIR=config.DATA+'/numbers';NEW=config.WORK+'/numbers'
def lines(name,d=None):return open('%s/%s.txt'%(d or DIR,name),encoding='utf8').read().splitlines()
def write(name,l,d=None):
    os.makedirs(d or NEW,exist_ok=True)
    with open('%s/%s.txt'%(d or NEW,name),'w',encoding='utf8',newline='\n') as f:f.write(''.join(k+'\n' for k in l))
class Lines:
    def __init__(s,name,first,end):
        s.name,s.first,s.end=name,first,end;s.l=lines(name)
        s.old=len(s.l);s.ix={k:i for i,k in enumerate(s.l)}
        if len(s.ix)!=len(s.l):raise SystemExit('data/numbers/%s.txt names something twice'%name)
    def add(s,keys):
        "Give new keys the next free slots, in sorted order, so that the order of processing does not matter."
        for k in sorted(set(keys)-s.ix.keys()):
            s.ix[k]=len(s.l);s.l.append(k)
            if s.first+len(s.l)>s.end:raise SystemExit('no numbers left for '+s.name)
    def __getitem__(s,k):return s.first+s.ix[k]
statics=Lines('statics',STATIC,0x810000);worlds=Lines('worlds',0,64);plants=Lines('plants',PLANT,GRASS);doors=Lines('doors',DOOR,0x820000)
def cell(world,gx,gy):
    "Each world has room for 128 by 128 cells, from (-64,-64) to (63,63)."
    if not(-64<=gx<64 and -64<=gy<64):raise SystemExit('cell outside the numbered area: %s %d %d'%(world,gx,gy))
    return CELL+worlds[world]*0x4000+(gy+64)*128+gx+64
def save():
    for s in(statics,worlds,plants,doors):write(s.name,s.l)
    return {s.name:(len(s.l),len(s.l)-s.old) for s in(statics,worlds,plants,doors)}
def accept():
    "Make the lists of the last build the permanent ones."
    L={n:(lines(n),lines(n,NEW)) for n in('statics','worlds','plants','doors','cast','spawns','travelers')}
    for n,(a,b) in L.items():
        if b[:len(a)]!=a:raise SystemExit('%s.txt of the last build does not continue the list in data/numbers. Build again first.'%n)
    for n,(a,b) in L.items():
        if len(b)>len(a):write(n,b,DIR)
        print('%-8s %d lines, %d new'%(n,len(b),len(b)-len(a)))
