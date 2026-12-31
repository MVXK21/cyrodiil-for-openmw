"""Frame times on walks through the passages of the Imperial City. python tests/open/mkpace.py writes tests/pace0 (as it is) and tests/pacenone (nobody lives in Cyrodiil). One game at a time.
pictures.ps1 -name pace0 -secs 110, or in a big list with modlist.py. Prints for each walk: median, slowest 1%, longest frame, frames over 50 and 100 thousandths of a second."""
import os,shutil,re,math
G=[tuple(map(float,m)) for m in re.findall(r'\{(-?[\d.]+),(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)[^}]*\}',open('Cyrodiil/scripts/cyrodiil/cities.lua').read().split('gates=')[1])]
L=[]
for g in G:
    x,y=(g[0]+g[2])/2-28672,(g[1]+g[3])/2-63424;r=math.hypot(x,y);d=math.hypot(g[2]-g[0],g[3]-g[1]);u=((g[2]-g[0])/d,(g[3]-g[1])/d)
    L.append((r,g,u))
import collections;print(len(G),sorted(round(r) for r,_,_ in L))
ring=sorted((l for l in L if 5000<l[0]<8500),key=lambda l:math.atan2(l[1][1]-63424,l[1][0]-28672));pal=[l for l in L if l[0]<5000][:2]
W=[]
for r,g,u in ring[::max(1,len(ring)//5)][:5]+pal:
    s=(g[0]-u[0]*1300,g[1]-u[1]*1300);e=(g[2]+u[0]*1500,g[3]+u[1]*1500);W.append('{%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f}'%(*s,*g[:4],*e))
for n in('pace0','pacenone'):
    d='tests/'+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts/cyrodiil');open(d+'/%s.omwscripts'%n,'w').write('GLOBAL: scripts/og_g.lua\nPLAYER: scripts/pc_p.lua\nPLAYER: scripts/unpause.lua\n')
    for f in('tests/open/og_g.lua','tests/open/pc_p.lua','tests/hop/scripts/unpause.lua'):shutil.copy(f,d+'/scripts/')
    open(d+'/scripts/list.lua','w').write('return{'+','.join(W)+'}\n')
    if n=='pacenone':open(d+'/scripts/cyrodiil/spawns.lua','w').write('return{}\n')
