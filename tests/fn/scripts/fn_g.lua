local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types')
local function where(p) return tostring(p.cell.worldSpaceId)..' '..tostring(p.cell.id)..' name='..tostring(p.cell.name)..' ext='..tostring(p.cell.isExterior)..' pos='..tostring(p.position) end
return{eventHandlers={
 FnGo=function(d) local p=world.players[1];local a;for i=1,#world.cells do local x=world.cells[i];if x and tostring(x.id):find('FormId') then a=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end
  local c=world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),world.getCellById(a..'08fd42'));p:teleport(c,util.vector3(d[1],d[2],d[3]),{onGround=true}) end,
 FnDoor=function(d) local p=world.players[1];local best,bd;print('FN before',where(p))
  for _,o in ipairs(p.cell:getAll(types.ESM4Door)) do local ok,t=pcall(types.ESM4Door.isTeleport,o);if ok and t then local r=(o.position-p.position):length();if not bd or r<bd then best,bd=o,r end end end
  if not best then print('FN no teleport door') return end
  print('FN door',best.recordId,'dist',bd,'dest',types.ESM4Door.destCell(best) and types.ESM4Door.destCell(best).id);best:activateBy(p) end,
 FnWhere=function(l) local p=world.players[1];local n=0;for _,a in ipairs(world.activeActors) do n=n+1 end;print('FN',l,where(p),'activeActors',n) end}}
