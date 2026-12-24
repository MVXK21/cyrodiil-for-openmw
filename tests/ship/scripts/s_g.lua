-- Ebonheart to the Waterfront and back with the real travel window, then a shop.
local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types');local was,friend,dueF;local core=require('openmw.core')
local function find(id) for _,a in ipairs(world.activeActors) do if a.recordId==id then return a end end end
local E={}
E.Is=function(id) if find(id) then world.players[1]:sendEvent('Here',id) end end
E.Dock=function() local p=world.players[1];world.createObject('gold_001',2000):moveInto(types.Actor.inventory(p));p:teleport('',util.vector3(20380,-102414,184),{onGround=true}) end
E.Friend=function() local p=world.players[1];local f=world.createObject('fargoth',1);friend=f;f:teleport(p.cell,p.position+util.vector3(60,60,20),{onGround=true});f:sendEvent('StartAIPackage',{type='Follow',target=p}) end
E.To=function(id) local p=world.players[1];local a=find(id);print('TRY find',id,a and a.position,'player',p.position,p.cell.name);if a then local f=a.rotation*util.vector3(0,130,0)
  p:teleport(a.cell,a.position+f+util.vector3(0,0,10),{onGround=true,rotation=util.transform.rotateZ(a.rotation:getYaw()+math.pi)}) end end
E.Ask=function(m) world.players[1]:sendEvent('Open',{m[1],find(m[2])}) end
E.House=function(id) local c=world.getCellById(require('openmw.core').getFormId('CyrodiilWorld.esm',id));local o=c:getAll()[1];world.players[1]:teleport(c,o.position,{onGround=true}) end
return{eventHandlers=E,engineHandlers={onUpdate=function() local p=world.players[1];if not p then return end;local c=p.cell;local w=tostring(c.isExterior and c.worldSpaceId or c.id)
  if dueF and core.getRealTime()>dueF then dueF=nil;local f=friend;print('TRY friend',f and f:isValid() and f.cell and f.cell.id,f and f.position,'player',p.position,'health',f and types.Actor.stats.dynamic.health(f).current);if f then f:sendEvent('ShowPackage') end end
  if was~=w then was=w;dueF=core.getRealTime()+1.5;print('TRY DONE '..(w:find('FormId') and 'cyrodiil' or w:find('default') and 'morrowind' or 'between'),w,'hour',math.floor(world.getGameTime()/360)/10,'fargoth',find('fargoth')~=nil) end end}}
