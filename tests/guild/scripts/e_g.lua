-- The guild's teleportation with real clicks, a companion, and a rented room from question to sleep.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local E={};local f,was
local function find(id) for _,a in ipairs(world.activeActors) do if a.recordId==id then return a end end end
E.Go=function(d) world.players[1]:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',d[1])),util.vector3(d[2],d[3],d[4]),{onGround=true}) end
E.Gold=function(n) world.createObject('gold_001',n):moveInto(types.Actor.inventory(world.players[1])) end
E.Friend=function() local p=world.players[1];f=world.createObject('fargoth',1);f:teleport(p.cell,p.position+util.vector3(40,40,10),{onGround=true});f:sendEvent('StartAIPackage',{type='Follow',target=p}) end
E.Ask=function(m) local a=find(m[2]);if a then world.players[1]:sendEvent('Open',{m[1],a}) else print('TRY BAD nobody',m[2]) end end
E.State=function(w) local p=world.players[1];print('TRY',w,p.cell.name,p.position,'gold',types.Actor.inventory(p):countOf('gold_001'),'friend here',f and f:isValid() and f.cell==p.cell,'hour',math.floor(world.getGameTime()/360)/10,'room',world.mwscript.getGlobalVariables(p).cyp_room_olav,'here',world.mwscript.getGlobalVariables(p).cyp_here) end
E.Bed=function(num) local p=world.players[1];for _,o in ipairs(p.cell:getAll(types.ESM4Furniture)) do if tostring(o.id):lower():find(num..'$') then o:activateBy(p);return end end;print('TRY BAD no bed',num) end
E.Hours=function(h) world.advanceTime(h) end
return{eventHandlers=E,engineHandlers={onUpdate=function() local p=world.players[1];if p and p.cell.name~=was then was=p.cell.name;print('TRY DONE '..was:gsub('%W','')) end end}}
