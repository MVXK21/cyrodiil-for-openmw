"""Does anybody stand sunk into paving or stairs in the open cities? python tests/open/mksink.py writes tests/sink0-2: 0 arrives straight in every district, 1 comes in from outside overland (glides, so nobody is placed at
once), 2 goes from district to district. A person is sunk if a ray down through the middle of the body meets a floor 15 to 100 above the feet. tests/run.sh 95 sink0 sink1 sink2"""
import os,shutil,math
X,Y=28672,63424
def ring(r,k,o=0):a=math.radians(60*k+o);return X+r*math.cos(a),Y+r*math.sin(a)
D=[ring(7000,k) for k in range(6)]
ROUTES=[[('at',p) for p in D+[(37952,47328),(37440,78592),(X,Y+3000)]]+[('at',ring(26000,5)),('to',(X,Y-3000)),('to',(X-4000,Y+800)),('to',(X-8500,Y+800)),('to',(X-20000,Y)),('to',(X-9000,Y+300)),('to',(X-3500,Y+300))],
 [('at',ring(26000,0)),('to',ring(7000,0)),('to',ring(26000,1)),('to',ring(7000,1)),('to',ring(26000,3)),('to',ring(7000,3)),('to',ring(26000,4)),('to',ring(7000,4))],
 [('at',D[0])]+[('to',p) for p in D[1:]+D[:1]+[(X,Y+3000),D[4]]]]
for n,r in enumerate(ROUTES):
    d='tests/sink%d'%n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts')
    open(d+'/sink%d.omwscripts'%n,'w').write('GLOBAL: scripts/og_g.lua\nGLOBAL: scripts/sk_g.lua\nPLAYER: scripts/sk_p.lua\nPLAYER: scripts/unpause.lua\n')
    shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/');shutil.copy('tests/open/og_g.lua',d+'/scripts/');shutil.copy('tests/open/sk_p.lua',d+'/scripts/');shutil.copy('tests/open/sk_g.lua',d+'/scripts/')
    open(d+'/scripts/list.lua','w').write('return{'+','.join("{'%s',%.0f,%.0f}"%(k,*p) for k,p in r)+'}\n')
