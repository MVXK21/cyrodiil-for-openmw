-- Regional weather for Cyrodiil. Oblivion cells carry no region OpenMW understands, so the engine keeps rolling weather
-- for the last Morrowind region visited (ash storms!). We pick from our own climates and overrule anything else.
local world=require('openmw.world');local core=require('openmw.core')
local map=require('scripts.cyrodiil.regions')
local CLIMATE={ -- weights
 g={clear=55,cloudy=30,foggy=3,overcast=5,rain=5,thunderstorm=2},          -- Gold Coast
 w={clear=50,cloudy=30,foggy=5,overcast=7,rain=6,thunderstorm=2},          -- West Weald
 h={clear=40,cloudy=30,foggy=8,overcast=10,rain=9,thunderstorm=3},         -- Heartlands, Great Forest
 c={clear=30,cloudy=30,foggy=10,overcast=18,rain=9,thunderstorm=3},        -- Colovian Highlands
 n={clear=30,cloudy=25,foggy=14,overcast=10,rain=15,thunderstorm=6},       -- Nibenay
 b={clear=22,cloudy=22,foggy=18,overcast=10,rain=18,thunderstorm=10},      -- Blackwood
 v={clear=35,cloudy=25,foggy=12,overcast=18,rain=8,thunderstorm=2},        -- Valus Mountains
 j={clear=25,cloudy=20,overcast=20,snow=30,blizzard=5}}                    -- Jeralls, Bruma
local ORDER={'clear','cloudy','foggy','overcast','rain','thunderstorm','snow','blizzard'}
local rec={};for _,w in pairs(core.weather.records) do rec[w.recordId:lower()]=w;if w.name then rec[w.name:lower()]=w end end
rec.thunderstorm=rec.thunderstorm or rec.thunder
local engineRegion='ashlands region' -- region the engine believes we are in
local want,zone,untilHour=nil,nil,0
local timer=99 -- run on the very first frame, to learn the starting region
local function zoneAt(p)
  local x,y=math.floor(p.x/4096)-map.x0+1,math.floor(p.y/4096)-map.y0+1
  local row=map.rows[y];local z=row and row:sub(x,x);return CLIMATE[z] and z or 'h'
end
local function roll(z)
  local c,total=CLIMATE[z],0;for _,k in ipairs(ORDER) do total=total+(rec[k] and c[k] or 0) end
  local r=math.random()*total
  for _,k in ipairs(ORDER) do local v=rec[k] and c[k] or 0;if v>0 then r=r-v;if r<=0 then return k end end end
  return 'clear'
end
local function choose(p)
  local now=core.getGameTime()/3600;local z=zoneAt(p.position)
  if not want or now>=untilHour or z~=zone then
    -- crossing a border keeps the current weather if the new climate allows it
    if not want or now>=untilHour or not CLIMATE[z][want] then want=roll(z);untilHour=now+4+math.random()*8;print('CYP weather',z,want) end
    zone=z
  end
end
-- After jail (jail.lua): the game was in Morrowind for a moment, perhaps in an ash storm, and days have passed. For each 20 hours it rolls that region's weather anew, one roll per frame, and passing
-- time ends every change of weather at once. So this is asked for in several frames, while the screen is still black.
local function skyNow() local p=world.players[1];choose(p);core.weather.changeWeather(engineRegion,rec[want]);world.advanceTime(.001) end
local function onUpdate(dt)
  timer=timer+dt;if timer<1 then return end;timer=0
  local p=world.players[1];local c=p and p.cell;if not c or not c.isExterior then return end
  if not tostring(c.worldSpaceId):find('FormId') then if c.region and c.region~='' then engineRegion=c.region end;want=nil return end
  choose(p)
  local target=core.weather.getNext(c) or core.weather.getCurrent(c)
  if not target or target.recordId~=rec[want].recordId then core.weather.changeWeather(engineRegion,rec[want]) end
end
return{engineHandlers={onUpdate=onUpdate,
  onSave=function() return{r=engineRegion,w=want,z=zone,u=untilHour} end,
  onLoad=function(d) if d then engineRegion,want,zone,untilHour=d.r or engineRegion,d.w,d.z,d.u or 0 end end},
 eventHandlers={CypRegion=function(r) engineRegion=r end,CypSkyNow=skyNow,CypSetWeather=function(w) if rec[w] then want=w;untilHour=core.getGameTime()/3600+8 end end}}
