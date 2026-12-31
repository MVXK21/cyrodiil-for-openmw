local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local L=require('scripts.list')
local V=util.vector3;local WAIT=L.wait;local SP={};for _,l in pairs(require('scripts.cyrodiil.spawns')) do for id,x,y,z in l:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),[^;]+') do id=id:lower();if id:find('^cyp_') then SP[id]=SP[id] or {};table.insert(SP[id],{tonumber(x),tonumber(y),tonumber(z)}) end end end
local i,t,state,wait=0,-8,'next',0;local ever,seen={},{};local MASK=nearby.COLLISION_TYPE.World+nearby.COLLISION_TYPE.HeightMap
local function look(tag) local n,s,h=0,0,0;for _,a in ipairs(nearby.actors) do if a.type==types.NPC and a.recordId:find('^cyp_') and a.enabled~=false and not types.Actor.isDead(a) then n=n+1;seen[a.id]=true;local p=a.position
  local bd=false;for _,q in ipairs(SP[a.recordId] or {}) do if (q[1]-p.x)^2+(q[2]-p.y)^2<60^2 and q[3]-p.z>100 and q[3]-p.z<400 then bd=true;if tag=='at' or not ever[a.id..'d'] then ever[a.id..'d']=true;print(('GT %s BURIED? %s at %d %d %d listed +%d'):format(tag,a.recordId,p.x,p.y,p.z,q[3]-p.z)) end end end
  local r=nearby.castRay(p+V(0,0,100),p+V(0,0,15),{ignore=a,collisionType=MASK});if r.hit then s=s+1;if not ever[a.id] then ever[a.id]=true;print(('GT SUNK %s at %d %d %d floor +%d, player at %d'):format(a.recordId,p.x,p.y,p.z,r.hitPos.z-p.z,(p-self.position):length())) end end end end
 local x=0;for _ in pairs(ever) do x=x+1 end;local q=0;for _ in pairs(seen) do q=q+1 end;print(('GT %s stop %d: awake %d, sunk now %d; ever sunk %d of %d'):format(tag,i,n,s,x,q)) end
local last=0;local n0,asked
return{engineHandlers={onFrame=function() local rn=core.getRealTime();n0=n0 or rn;if core.isWorldPaused() then if rn-n0>6 and not asked then asked=true;print('TRY CLICK 640 375 resume') end return end;if asked==true then asked=1;print('TRY DONE resume') end
 if I.UI.getMode() then I.UI.setMode() end;t=t+math.min(core.getRealFrameDuration(),.1);if t<0 then return end;local e=L[i]
 if state=='next' then i=i+1;e=L[i];if not e then print('GT finished');print('TRY over');t=-1e9 return end
  if e[1]=='at' then core.sendGlobalEvent('OpAt',{e[2],e[3],3900,0});state='rest';wait=WAIT or 4.5 else state='glide' end;t=0
 elseif state=='glide' then if t<.1 then return end;t=0;local p=self.position;local dx,dy=e[2]-p.x,e[3]-p.y;local d=math.sqrt(dx*dx+dy*dy) -- 2500 a second, low enough for crowd.lua, over roofs or through walls
  if d<300 then state='rest';wait=2 else local k=250/d;core.sendGlobalEvent('SkGo',{p.x+dx*k,p.y+dy*k,4000}) end
  last=last+1;if last%15==0 then look('way') end
 elseif t>wait then look('at');state='next';t=0 end end}}
