local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
local opt=require('scripts.tour_opts')
local CELL={['1c319']='00661c',['1c31a']='00ac07',['2c107']='01bffc',['2c109']='01bd6f',['2c10a']='01bdbe',['2c10b']='01bcf4',['2c10f']='01c29f',['1c31b']='08fd42',['0003c']='005fc6',['1c318']='003508',['1c31c']='005df0',['1c31d']='00a787',['3633e']='00084b',['2c108']='01bd35'};local prefix
local function anchor(ws)
  if not prefix then for i=1,#world.cells do local x=world.cells[i];if x and tostring(x.id):find('FormId') then prefix=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
  return world.getCellById(prefix..CELL[ws]) or world.getCellById(prefix..CELL[ws]:gsub('^0',''))
end
return{eventHandlers={TourGo=function(d)
  local p=world.players[1];pcall(function() world.mwscript.getGlobalVariables(p).gamehour=d.hour or 11 end)
  local a=anchor(d.ws);if not a then print('TOUR no anchor',d.ws,prefix) return end
  local c=world.getExteriorCell(math.floor(d.x/4096),math.floor(d.y/4096),a)
  local ok,h=pcall(core.land.getHeightAt,util.vector3(d.x,d.y,0),c)
  print('TOUR to',c.worldSpaceId,c.id,'land',ok,h,'region',c.region,'water',c.waterLevel)
  local function H(v) local o,q=pcall(core.land.getHeightAt,util.vector3(v[1],v[2],0),c);return math.max(o and q or 0,0) end
  p:sendEvent('TourZ',{c=H(d.c),l=H(d.l)})
  p:teleport(c,util.vector3(d.x,d.y,d.z),{onGround=not opt.noground})
  if not opt.noweather then pcall(function() for _,w in pairs(core.weather.records) do if w.recordId=='clear' or w.name=='Clear' then core.weather.changeWeather(c.region or '',w) end end end) end
end}}
