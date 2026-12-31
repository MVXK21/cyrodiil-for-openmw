"""Do the travelers walk? python tests/open/mktrav.py writes tests/trav0-2: stands beside roads and at every bridge, lets groups set out, and tells how far each walked, who swam, sank or got stuck. tests/run.sh 150 trav0 trav1 trav2"""
import os,shutil
S=[('Cheydinhal',98000,88000,0),('Talos Plaza gate',16500,63424,1800),('ring road',54000,70000,0),('Bruma',34000,126000,0),('south of Bravil',84864,-68480,240),('Cheydinhal gate',112000,91000,0)]
A=[('Weye bridge',2400,63424,1050),('Niben bridge north',60900,31550,1650),('Panther River',112700,12930,560),('Imperial Bridge Inn',123520,-23424,1060),('east of Bravil',120448,-58496,480),('west of Bravil',56448,-32128,260),
 ('lake south',10200,29700,560),('Chorrol',-51000,87500,0),('Skingrad',-90000,-1000,0),('Leyawiin',88000,-125000,0),('Bruma',34000,126000,0),('Anvil',-196000,-13000,0),('Cheydinhal',98000,88000,0),('Talos Plaza gate',16500,63424,1800),('ring road',54000,70000,0)]
R=[l.split('|')[0].split() for l in open('data/roads.txt').read().split('edges ')[0].splitlines()[2:]]
def snap(s): # the nearest junction or end of a road
    n,x,y,z=s
    if z:return s
    a=min(R,key=lambda p:(int(p[0])-x)**2+(int(p[1])-y)**2);return n,int(a[0]),int(a[1]),int(a[2])+40
for k in range(3):
    n='trav%d'%k;d='tests/'+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts')
    open(d+'/%s.omwscripts'%n,'w').write('GLOBAL: scripts/og_g.lua\nGLOBAL: scripts/tr_g.lua\nPLAYER: scripts/tr_p.lua\nPLAYER: scripts/unpause.lua\n');shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/')
    for f in('og_g','tr_g','tr_p'):shutil.copy('tests/open/%s.lua'%f,d+'/scripts/')
    open(d+'/scripts/list.lua','w').write('return{'+','.join("{'%s',%d,%d,%d}"%snap(s) for s in S[k::3])+'}\n')
