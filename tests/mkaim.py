"""Writes tests/aim0-2: can the player point at the doors? python tests/mkaim.py REGEX (on the world's name) or the numbers of doors (file.json or 030212,02f522,...),
then tests/run.sh SECONDS aim0 aim1 aim2, about 2.5 s for a stop. With "3/6" takes the third of six parts. With "pic" at the end every stop takes a picture: tests/pictures.ps1 -name aim0 and so on.
From the spot where one comes out of a door, rays go from the eyes to nine points on that door, as the game does to find what one looks at."""
import sys,os,json,math,struct,shutil,collections,re;sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import tes4,config;from tes4 import z
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R};W={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'};a=sys.argv[1];pic=sys.argv[-1]=='pic'
ids={int(i,16) for i in (json.load(open(a)) if a.endswith('.json') else a.split(','))} if a.endswith('.json') or re.fullmatch('[0-9a-f]{6}(,[0-9a-f]{6})*',a) else None;pat=None if ids else re.compile(a)
stops=collections.defaultdict(list)
for r in R:
    if r.type!='REFR' or b'XTEL' not in r.d():continue
    t,x,y,h,_,_,yaw=struct.unpack_from('<I6f',r.d()[b'XTEL']);d=B[t] # r leads to a place in front of d
    if (d.id not in ids) if ids else (not d.world or not pat.search(W[d.world])):continue
    dest=B[struct.unpack_from('<I',d.d()[b'XTEL'])[0]] if b'XTEL' in d.d() else None
    dp=struct.unpack_from('<2f',d.d()[b'DATA']);name=(z(B[dest.cell].d().get(b'EDID',b'')) or W.get(dest.world,'')) if dest else 'NOWHERE'
    stops[(d.world or 0,d.cell,int(x//4096),int(y//4096)) if d.world else (0,d.cell,0,0,d.id if pic else 0)].append((d.id,x,y,h,name.replace("'",""),math.atan2(dp[0]-x,dp[1]-y)))
L=sorted(stops.items());part=[x for x in sys.argv if re.fullmatch('\\d+/\\d+',x)]
if part:k,m=map(int,part[0].split('/'));L=L[len(L)*(k-1)//m:len(L)*k//m]
print('stops',len(L),'doors',sum(len(v) for _,v in L))
for n in range(3):
    d='tests/aim%d'%n;os.makedirs(d+'/scripts',exist_ok=True)
    open(d+'/aim%d.omwscripts'%n,'w',newline='\n').write('GLOBAL: scripts/aim_g.lua\nPLAYER: scripts/aim_p.lua\n')
    k=len(L);part=L[k*n//3:k*(n+1)//3]
    open(d+'/scripts/list.lua','w',newline='\n').write('return{\n'+''.join("{'%06x',%d,%d,'%s',{%s}},\n"%(c,x,y,W.get(w,''),','.join("{'%06x',%.0f,%.0f,%.0f,'%s',%.3f}"%v for v in vs)) for (w,c,x,y,*_),vs in part)+'}\n')
    open(d+'/scripts/aim_g.lua','w',newline='\n').write("""local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types');local core=require('openmw.core');local L=require('scripts.list')
local i,t,state=0,-9,'next'
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if state=='next' then i=i+1;local e=L[i];if not e then if i==#L+1 then p:sendEvent('AimEnd') end;t=-1e9;return end
  local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',tonumber(e[1],16)));if e[4]~='' then c=world.getExteriorCell(e[2],e[3],c) end;local d=e[5][1]
  p:teleport(c,util.vector3(d[2],d[3],d[4]+5),{rotation=util.transform.rotateZ(d[6])});state='wait';t=0
 elseif state=='wait' and t>(L[i][4]=='' and .3 or 1.2) then local s={};local want={};for _,d in ipairs(L[i][5]) do want[d[1]]=d end
  for x=-1,1 do for y=-1,1 do local c=p.cell;if c.isExterior then c=world.getExteriorCell(L[i][2]+x,L[i][3]+y,c) elseif x~=0 or y~=0 then c=nil end;for _,o in ipairs(c and c:getAll() or {}) do local w=want[id(o)];if w and tostring(o.id):find('FormId') or w and tostring(o.id):find('0x') then s[#s+1]={o,w} end end end end
  p:sendEvent('Aim',{i,L[i][4],s,#L[i][5]});state='answer';t=0
 elseif state=='answer' and t>2 then print('GT BAD no answer at stop',i);state='next' end end},
 eventHandlers={Aimed=function() state='next';t=0 end}}
""")
    open(d+'/scripts/aim_p.lua','w',newline='\n').write("""local self=require('openmw.self');local STILL=require('scripts.cyrodiil.objects_data').still;local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local core=require('openmw.core');local V=util.vector3;local all,bad,helped=0,0,0
local function what(o) local ok,r=pcall(function() return o.type.record(o) end);return tostring(o.type)..' '..tostring(o.id)..' '..(ok and r and (r.model or r.name) or '') end
local job;local function aim(d)
 if #d[3]<d[4] then print('GT BAD',d[2],'found',#d[3],'of',d[4]) end
 for _,e in ipairs(d[3]) do local o,w=e[1],e[2];local eye=V(w[2],w[3],w[4]+118);local b=o:getBoundingBox();local hits,block=0,{}
  local s=b.halfSize;for _,dz in ipairs({-.5,0,.5}) do for _,k in ipairs({-.5,0,.5}) do
   local a=b.center+V(0,0,s.z*dz);local side=(a-eye):cross(V(0,0,1)):normalize()*math.min(math.max(s.x,s.y),200)*k;a=a+side
   local u=(a-eye):normalize();local r=nearby.castRenderingRay(eye+u*math.min(32,(a-eye):length()*.4),eye+u*((a-eye):length()+60),{ignore=self});if r.hit and r.hitObject and r.hitObject.id==o.id then if (r.hitPos-eye):length()<400 then hits=hits+1 end elseif r.hit then local n=r.hitObject and what(r.hitObject) or 'land';block[n]=(block[n] or 0)+1 end end end
  -- a trap door or a piece of ladder that passes the player on to this door will do as well
  if hits<4 then for _,q in ipairs(nearby.doors) do local k=('000000'..tostring(q.id):match('%x+$')):sub(-6):lower();local t=STILL[k];if t and t[1]:find(w[1],1,true) then
    local c=q:getBoundingBox();for _,x in ipairs({-.5,0,.5}) do for _,y in ipairs({-.5,0,.5}) do local a=c.center+V(c.halfSize.x*x,c.halfSize.y*y,0);local u=(a-eye):normalize()
     local r=nearby.castRenderingRay(eye+u*5,eye+u*400,{ignore=self});if r.hit and r.hitObject and r.hitObject.id==q.id then hits=hits+1 end end end;if hits>=4 then helped=helped+1;break end end end end
  all=all+1;local far=(b.center-eye):length()
  if hits<4 then bad=bad+1;local t='';for n,c in pairs(block) do t=t..' | '..c..'x '..n end;print('GT '..(b.halfSize.x<0 and 'marker' or next(block)==nil and 'far' or hits==0 and 'BLOCKED' or 'poor'),d[2],w[1],w[5],'hits',hits,'dist',math.floor(far),'size',tostring(s),t) end end
 end
local shot,till=0
return{engineHandlers={onFrame=function() if till then if core.getRealTime()>till then till=nil;core.sendGlobalEvent('Aimed') end elseif job then local d=job;job=nil;if #d[3]>0 then aim(d) else print('GT BAD nothing at',d[1]) end;@@ end end},eventHandlers={AimEnd=function() print('GT finished doors',all,'bad',bad,'reached through another one',helped);print('TRY over') end,Aim=function(d) job=d end}}
""".replace('@@',"shot=shot+1;print('TRY PICTURE p'..shot,d[3][1] and d[3][1][2][1]);till=core.getRealTime()+1.1" if pic else "core.sendGlobalEvent('Aimed')"))
