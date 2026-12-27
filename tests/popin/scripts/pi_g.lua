-- Does anybody appear where the player can see it? First through every door between the districts of the Imperial City (who is there when the black goes, who has come 2.5 s later),
-- then over the walls of every city, noting how far away people are when they first appear. pictures.ps1 -name popin -secs 290
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local L=require('scripts.list')
local i,t,state,first,ready,late,dark,slow=0,-9,'go',nil,false,0,0,0;local seen,near,shut
local function any() return world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777)) end
local function ext(x,y) return world.getExteriorCell(math.floor(x/4096),math.floor(y/4096),any()) end
local function who() local s={};for _,a in ipairs(world.activeActors) do if a.type~=types.Player and a.enabled and a.recordId:find('^cyp_') then s[a.id]=a end end;return s end
local function num(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
return{eventHandlers={PiReady=function() if state=='wait' and not ready then ready=true;dark=dark+1;first=who();slow=math.max(slow,t);shut=t end end},
engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end;local n=#L.doors
 if state=='go' then i=i+1
  if i<=n then local d=L.doors[i];p:teleport(ext(d[4],d[5]),util.vector3(d[4],d[5],d[6]+20));state='there';t=0
  elseif i==n+1 then print('GT doors',n,'black screens',dark,'slowest',slow,'late',late);p:sendEvent('PiFly',true);t=0
  elseif i-n-1<=#L.cities then local c=L.cities[i-n-1];p:teleport(ext(c[2]-15000,c[3]),util.vector3(c[2]-15000,c[3],c[4]+3600),{rotation=util.transform.rotateZ(math.pi/2)});state='settle';t=0
  else print('GT finished');t=-1e9 end
 elseif state=='there' and t>3 then ready=false;state='wait';t=0;local d=L.doors[i];for _,o in ipairs(ext(d[4],d[5]):getAll(types.ESM4Door)) do if num(o)==d[1] then o:activateBy(p) end end
 elseif state=='wait' then if ready and t>shut+2.5 then local k={};for id,a in pairs(who()) do if not first[id] then late=late+1;k[#k+1]=('%s at %d'):format(a.recordId,(a.position-p.position):length()) end end;if #k>0 then print('GT LATE',L.doors[i][1],table.concat(k,', ')) end;state='go';t=0
  elseif t>7 then print('GT BAD no black screen',L.doors[i][1],p.position);state='go';t=0 end
 elseif state=='settle' and t>7 then seen=who();near={};state='fly';t=0;p:sendEvent('PiGo',true)
 elseif state=='fly' then for id,a in pairs(who()) do if not seen[id] then seen[id]=true;local v=a.position-p.position;near[#near+1]=math.sqrt(v.x^2+v.y^2) end end
  if t>17 then p:sendEvent('PiGo',false);table.sort(near);local c,e=0,0;for _,x in ipairs(near) do if x<2500 then c=c+1 elseif x<4000 then e=e+1 end end;local q=L.cities[i-n-1]
   print(('GT over %s: %d people came into view, nearest %d away, under 2500: %d, under 4000: %d; flew to %d of 15000, height %d'):format(q[1],#near,near[1] or -1,c,e,p.position.x-q[2]+15000,p.position.z));state='go';t=0 end end end}}
