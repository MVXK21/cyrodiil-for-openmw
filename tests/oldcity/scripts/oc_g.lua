local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
return{eventHandlers={
 OcGo=function(e) local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4]));world.players[1]:teleport(world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),c),util.vector3(e[1],e[2],e[3])) end,
 OcMess=function() local p=world.players[1] -- leave traces: a bottle on the ground, somebody dead, something taken
  world.createObject('misc_com_bottle_01',3):teleport(p.cell,p.position+util.vector3(60,60,20))
  local n=0;for _,a in ipairs(world.activeActors) do if n<2 and a.recordId:find('^cyp_ped') then n=n+1;a:addScript('scripts/oc_die.lua') end end
  for _,t in ipairs({'ESM4Miscellaneous','ESM4Potion','ESM4Ingredient','ESM4Flora'}) do for _,o in ipairs(p.cell:getAll(types[t])) do if o.enabled then o:activateBy(p);print('TRY took',t,o.id);break end end end end,
 OcWho=function(n) local p=world.players[1];local a,d,b,off=0,0,0,0;for _,x in ipairs(world.activeActors) do if x.type~=types.Player then a=a+1;if types.Actor.isDead(x) then d=d+1 end end end
  for dx=-1,1 do for dy=-1,1 do local c=world.getExteriorCell(p.cell.gridX+dx,p.cell.gridY+dy,p.cell);for _,o in ipairs(c:getAll(types.Miscellaneous)) do if o.recordId=='misc_com_bottle_01' then b=b+o.count end end
   for _,t in ipairs({'ESM4Miscellaneous','ESM4Potion','ESM4Ingredient'}) do for _,o in ipairs(c:getAll(types[t])) do if not o.enabled then off=off+1 end end end end end
  print(('TRY %s: land %s, %s, people %d, dead %d, bottles %d, taken things gone %d, at %s'):format(n,tostring(p.cell.worldSpaceId),p.cell.name,a,d,b,off,tostring(p.position))) end}}
