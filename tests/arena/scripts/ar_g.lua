local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local function cell(c) return world.getCellById(core.getFormId('CyrodiilWorld.esm',c)) end
return{eventHandlers={ArWake=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end,
 ArGo=function(d) world.players[1]:teleport(cell(d[1]),util.vector3(d[2],d[3],d[4]),{rotation=util.transform.rotateZ(d[5])}) end,
 ArLook=function(w) local p=world.players[1];local n,g={},{};for _,a in ipairs(world.activeActors) do if a.type~=types.Player and a.cell==p.cell then n[#n+1]=a.recordId end end
  for _,o in ipairs(p.cell:getAll(types.ESM4Door)) do local r=types.ESM4Door.record(o);if r.model:lower():find('irongate') then g[#g+1]=tostring(o.id):sub(-6)..(o.enabled and ' shut' or ' open')..math.floor(o.position.z) end end
  print('GT',w,'people',#n,table.concat(n,' '),'gates',table.concat(g,', '),'player',p.position) end,
 ArGate=function(id) local p=world.players[1];for _,o in ipairs(p.cell:getAll(types.ESM4Door)) do if tostring(o.id):lower():find(id,1,true) then o:activateBy(p);print('GT activated',o.id) end end end}}
