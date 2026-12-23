"""Independent check of trees against buildings, using OpenMW's own collision instead of collide.py.
python raytest.py world.esm PREFIX  -> writes tests/PREFIX0..2 (run with tests/run.sh). Each stop casts rays along the trunks of the tall trees around it.
Stops: every built-up block of the 20 city worlds, then the countryside blocks with the most trees near buildings."""
import sys,struct,re,collections,math,os,shutil
import tes4,collide;from tes4 import z
R=tes4.load(sys.argv[1]);B={r.id:r for r in R};pre=sys.argv[2]
K={r.id for r in R if r.type=='WRLD' and r.d().get(b'WNAM')==struct.pack('<I',0x3c)}|{0x3c};W={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'}
cell={};arch=collections.defaultdict(list);trees=[]
for r in R:
    if r.type=='CELL' and r.world in K and b'XCLC' in r.d():cell[r.world,struct.unpack_from('<ii',r.d()[b'XCLC'])]=r.id
    if r.type=='REFR' and r.world in K and not re.search('MQ16|E3|Empty|TGTemple',W[r.world]):
        d=r.d();t=B.get(struct.unpack('<I',d[b'NAME'])[0]);p=struct.unpack('<6f',d[b'DATA'])
        if not t or b'MODL' not in t.d():continue
        m=z(t.d()[b'MODL']);s=struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1
        if t.id>=0x800000:trees.append((r.world,m,p,s,r.id))
        elif re.match('architecture|dungeons',m.lower()):arch[r.world,int(p[0]//1024),int(p[1]//1024)].append(p)
P={};L=collections.defaultdict(list)
for w,m,p,s,i in trees:
    if m not in P:
        q=collide.treepoints(m.replace('\\','/'));P[m]=None
        if q and q[3]>=350:
            b=min(v[2] for v in q[0]);sl=collections.defaultdict(list)
            for v in q[0]:sl[int((v[2]-b)//100)].append(v)
            P[m]=[tuple(sum(v[a] for v in sl[k])/len(sl[k]) for a in range(3)) for k in sorted(sl) if k>=1]
    if not P[m] or len(P[m])<2:continue
    a,b=int(p[0]//1024),int(p[1]//1024)
    if not any((w,a+i_,b+j) in arch for i_ in(-1,0,1) for j in(-1,0,1)):continue
    M=collide.rot(0,0,p[5]);L[w,int(p[0]//12288),int(p[1]//12288)].append((i,[tuple(sum(M[k][n]*v[n] for n in range(3))*s+p[k] for k in range(3)) for v in P[m]]))
stops=[]
for k,l in L.items():
    c=(k[1]*3+1,k[2]*3+1);g=[(c[0]+a,c[1]+b) for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1))]
    if (k[0],c) in cell:stops.append((k[0]==0x3c,-len(l),cell[k[0],c],c,k[0],l))
stops.sort(key=lambda s:s[:3]);city=[s for s in stops if not s[0]];land=[s for s in stops if s[0]][:39]
print('city stops',len(city),'trees',sum(-s[1] for s in city),'| country stops',len(land),'of',sum(s[0] for s in stops),'trees',sum(-s[1] for s in land),'of',-sum(s[1] for s in stops if s[0]))
for n in range(3):
    d='../tests/%s%d'%(pre,n);os.makedirs(d+'/scripts',exist_ok=True);mine=(city+land)[n::3]
    open(d+'/ray.omwscripts','w').write('GLOBAL: scripts/ray_g.lua\nPLAYER: scripts/unpause.lua\nPLAYER: scripts/ray_p.lua\n');shutil.copy('../tests/hop/scripts/unpause.lua',d+'/scripts/')
    with open(d+'/scripts/stops.lua','w') as f:
        f.write('return{\n')
        for _,_,c,(a,b),w,l in mine:
            f.write("{c='%06x',w='%05x',x=%d,y=%d,t={%s}},\n"%(c,w,a*4096+2048,b*4096+2048,','.join("{'%x',%s}"%(i,','.join('%.0f,%.0f,%.0f'%v for v in q)) for i,q in l)))
        f.write('}\n')
    with open(d+'/scripts/arch.lua','w') as f: # OpenMW's Lua cannot read the model of an Oblivion object, so buildings are recognised by ID
        f.write('return{\n'+''.join("['%06x']='%s',\n"%(r.id,z(r.d()[b'MODL']).lower().split('\\')[-1]) for r in R if r.type in('STAT','DOOR','ACTI') and b'MODL' in r.d() and re.match('architecture|dungeons',z(r.d()[b'MODL']).lower()))+'}\n')
    open(d+'/scripts/ray_g.lua','w').write("""local world=require('openmw.world');local util=require('openmw.util');local pre
return{eventHandlers={RayGo=function(s) local p=world.players[1]
 if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
 p:teleport(world.getExteriorCell(math.floor(s.x/4096),math.floor(s.y/4096),world.getCellById(pre..s.c)),util.vector3(s.x,s.y,40000),{onGround=true}) end}}
""")
    open(d+'/scripts/ray_p.lua','w').write("""local nearby=require('openmw.nearby');local core=require('openmw.core');local util=require('openmw.util');local self=require('openmw.self');local types=require('openmw.types')
local S=require('scripts.stops');local A=require('scripts.arch');local k,t,busy=0,0,false;local total,rays,hits,any=0,0,0,0
return{engineHandlers={onUpdate=function(dt) t=t+dt
 if k==0 then if t>1.5 then k=1;t=0;core.sendGlobalEvent('RayGo',{c=S[1].c,x=S[1].x,y=S[1].y}) end;return end
 local s=S[k];if not s or t<1.2 or tostring(self.cell.worldSpaceId):sub(-5)~=s.w then return end
 local h0=hits
 for _,q in ipairs(s.t) do total=total+1;local bad
  for i=2,#q-5,3 do local a,b=util.vector3(q[i],q[i+1],q[i+2]),util.vector3(q[i+3],q[i+4],q[i+5])
   for n=1,8 do rays=rays+1;local r=nearby.castRay(a,b,{collisionType=nearby.COLLISION_TYPE.World});if not r.hit then break end
    any=any+1;local o=r.hitObject;local m=o and A[tostring(o.recordId):lower():match('(%x%x%x%x%x%x)$') or '']
    if m then bad=m;break end
    local d=(b-a):normalize();a=r.hitPos+d*8;if (b-a):dot(d)<=0 then break end end
   if bad then break end end
  if bad then hits=hits+1;print('RAY HIT',s.w,q[1],math.floor(q[2]),math.floor(q[3]),bad) end end
 if k==1 then local n=0;for _ in pairs(A) do n=n+1 end;print('RAY buildings known',n) end;print('RAY stop',k,'of',#S,self.cell.name,s.w,'trees',#s.t,'bad',hits-h0);k=k+1;t=0
 if S[k] then core.sendGlobalEvent('RayGo',{c=S[k].c,x=S[k].x,y=S[k].y}) else print('RAY finished trees',total,'rays',rays,'hits on anything',any,'BAD',hits) end end}}
""")
