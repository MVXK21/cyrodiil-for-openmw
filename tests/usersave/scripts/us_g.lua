-- The big list with a copy of the user's own save (Debug9): stairs, robes of people the save has placed already, the captain at Ebonheart, a gate of the Imperial City
local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local core=require('openmw.core');local P=require('scripts.cyrodiil.places');local V=util.vector3
local E={};local function me() return world.players[1] end
E.Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end
E.UIn=function(d) me():teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',d[1])),V(d[2],d[3],d[4]),{rotation=util.transform.rotateZ(d[5] or 0)}) end
E.UOut=function(d) world.mwscript.getGlobalVariables(me()).gamehour=12;me():teleport(world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777))),V(d[1],d[2],d[3]),{rotation=util.transform.rotateZ(d[4])}) end
E.UVvar=function(d) me():teleport(world.getExteriorCell(math.floor(d[1]/8192),math.floor(d[2]/8192)),V(d[1],d[2],d[3]),{rotation=util.transform.rotateZ(d[4])}) end
E.URobes=function(w) local n,ok=0,0;for _,a in ipairs(world.activeActors) do local r=P.robes[a.recordId];if r then n=n+1;local e=types.Actor.getEquipment(a,types.Actor.EQUIPMENT_SLOT.Robe);if e and e.recordId==r then ok=ok+1 else print('TRY BAD',a.recordId,e and e.recordId) end end end;print(('TRY %s robes %d of %d'):format(w,ok,n)) end
E.UCap=function(w) for _,a in ipairs(world.activeActors) do if a.recordId=='cyp_captain_ebonheart' then local best,who=1e9,'';for _,b in ipairs(world.activeActors) do if b~=a and b.type==types.NPC then local d=(b.position-a.position):length();if d<best then best,who=d,b.recordId end end end
  print(('TRY captain %s at %d %d %d, next to him %s at %d'):format(w,a.position.x,a.position.y,a.position.z,who,best));local f=a.rotation*V(0,190,0);if w=='late' then E.UVvar({a.position.x+f.x,a.position.y+f.y,a.position.z+15,math.atan2(-f.x,-f.y)}) end end end end
return{eventHandlers=E}
