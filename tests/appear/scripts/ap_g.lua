-- Does anybody appear after the screen has become bright? Goes to places nobody has visited, notes who is there when the black goes, and who is there 2.5 seconds later.
-- {x,y,z,a cell of the land} or an interior. On the last trip the answer is held back, to take a picture of the black screen
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local P=require('scripts.cyrodiil.places')
local L={};for _,t in ipairs(P.temples) do L[#L+1]={t.x,t.y,t.z+5,t.cell,t.name} end;for k,g in pairs(P.guides) do L[#L+1]={g.x,g.y,g.z+5,g.cell,g.name,true} end
local i,t,state,first,ready,frames,hold,worst,late=0,-9,'go',nil,nil,0,false,0,0
local function who() local s,n={},0;for _,a in ipairs(world.activeActors) do if not types.Player.objectIsInstance(a) then s[a.id]=a.recordId;n=n+1 end end;return s,n end
return{eventHandlers={Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end,CypArrived=function() if hold then return false end end,ApReady=function() if state=='wait' and not ready then ready=true;first={who()};first.t=t;first.f=frames end end},
engineHandlers={onUpdate=function(dt) t=t+dt;frames=frames+1;local p=world.players[1];if not p or t<.5 and state=='go' then return end
 if state=='go' then i=i+1;local e=L[i]
  if not e then if hold then return end;print('GT finished, slowest',worst,'people who appeared late',late);hold=true;e=L[1];p:sendEvent('ApHold') end
  local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4]));if not e[6] then c=world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),c) end
  p:teleport(c,util.vector3(e[1],e[2],e[3]));state='wait';t=0;frames=0;ready=nil
 elseif state=='wait' and not hold then
  if ready and t>first.t+2.5 then local s,n=who();local new={};for id,r in pairs(s) do if not first[1][id] then new[#new+1]=r;late=late+1 end end;worst=math.max(worst,first.t)
   print('GT',L[i][5],'ready after',math.floor(first.t*1000)/1000,'s',first.f,'frames; people',first[2],'later',n,'new:',table.concat(new,' '));state='go';t=.4 elseif t>8 then print('GT BAD no answer',L[i][5]);state='go' end end end}}
