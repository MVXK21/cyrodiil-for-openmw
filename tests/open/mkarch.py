"""The passages in the walls of the Imperial City. python tests/open/mkarch.py writes tests/arch0-1 (walk through every passage both ways, ask for a path as people take it, picture before and in the middle)
and tests/walltop (pictures from above and from the streets). Run: pictures.ps1 -name arch0 -secs 200."""
import sys,os,shutil,math;sys.path.insert(0,'tools')
import gates,open_cities as oc,tes4,struct
w=oc.World(oc.FILE);refs=[(q[0],q[2][1],q[1]) for q in w.refs[0x3c] if q[2][1].startswith(gates.P)];pairs,_=gates.openings(refs);L=[]
for k,(a,b) in enumerate(pairs,1):
    for n,(p,q) in enumerate(((a,b),(b,a))):
        far=lambda o:420 if a['m'] in gates.SLAB and o is b else 0;s=[p['at'][i]+p['way'][i]*(far(p) or 95) for i in(0,1)];g=[q['at'][i]+q['way'][i]*(far(q) or 180) for i in(0,1)];L.append("{name='g%02d%s',s={%.0f,%.0f,%.0f},g={%.0f,%.0f,%.0f}},"%(k,'ab'[n],*s,p['floor']+(70 if a['m'] in gates.SLAB else 30),*g,q['floor']))
for k in range(2):
    n='arch%d'%k;d='tests/'+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');open(d+'/%s.omwscripts'%n,'w').write('GLOBAL: scripts/og_g.lua\nPLAYER: scripts/arch_p.lua\n')
    shutil.copy('tests/open/og_g.lua',d+'/scripts/');shutil.copy('tests/open/arch_p.lua',d+'/scripts/');open(d+'/scripts/list.lua','w').write('return{\n'+'\n'.join(L[k::2])+'\n}\n')
