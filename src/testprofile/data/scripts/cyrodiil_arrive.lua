-- New games started from this profile begin inside Leyawiin's walls.
local world=require('openmw.world');local util=require('openmw.util')
local arrived=false
return{engineHandlers={onUpdate=function()
  if arrived then return end;local p=world.players[1];if not p then return end;arrived=true
  local pre;for i=1,#world.cells do local x=world.cells[i];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end
  pcall(function() world.mwscript.getGlobalVariables(p).gamehour=10 end)
  local c=world.getExteriorCell(22,-36,world.getCellById(pre..'08fd42'))
  p:teleport(c,util.vector3(92704,-145200,200),{onGround=true});print('CYP arrived in Leyawiin')
end,onSave=function() return{arrived=arrived} end,onLoad=function(d) arrived=not d or d.arrived end}}
