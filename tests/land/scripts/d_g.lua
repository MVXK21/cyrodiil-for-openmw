local world=require('openmw.world');local util=require('openmw.util');local I=require('openmw.interfaces')
return{eventHandlers={Sail=function() local p=world.players[1];local V=util.vector3
  for i,id in ipairs({'fargoth','vodunius nuccius','hrisskar flat-foot'}) do world.createObject(id,1):teleport('Imperial City Waterfront',V(18500+60*i,47900,20)) end
  p:teleport('Imperial City Waterfront',V(18500,47800,20)) end,
 Who=function() for _,a in ipairs(world.activeActors) do if (a.position-world.players[1].position):length()<450 then print('TRY near',a.recordId,a.position) end end end}}
