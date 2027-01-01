-- How the built-in map gets on the screen. Ours, not a copy: see tools/sync_ngla.py
-- It must leave Morrowind alone, so it does not take the place of the game's map window (I.UI.registerWindow would do that everywhere). In Cyrodiil the inventory is opened anew without that window
-- and our own is drawn. The full NGLA switches all of this off with  I.CyrodiilMap.enable(false)  if it knows Cyrodiil. map.lua and compass.lua both use this file, each with its own copy of it.
local self=require('openmw.self');local I=require('openmw.interfaces');local storage=require('openmw.storage')
local host={};local show,hide;local allowed,solo,showing=true,false,false
local mine,tries,wait,gone,keep=false,0,0,0,{}
local function here() local c=self.cell;return c and (tostring(c.id):find('FormId') or c.isExterior and tostring(c.worldSpaceId):find('FormId')) and true or false end
function host.attach(s,h) show,hide=s,h end
function host.open() solo=true;I.UI.setMode('Interface',{windows={}}) end
function host.enabled() -- compass.lua runs by itself and has to ask
  if not here() then return false end
  if show then return allowed end
  return I.CyrodiilMap~=nil and I.CyrodiilMap.isOn()
end
local function close() if showing then showing=false;hide() end end
local function onMode(d)
  if d.newMode~='Interface' then if not mine then tries=0;solo=false;close() end return end
  mine=false;if tries>0 or not host.enabled() then return end;tries=1;wait=0;gone=0
  keep={};for _,n in pairs(I.UI.getWindowsForMode('Interface')) do if n~='Map' and I.UI.isWindowVisible(n) then keep[#keep+1]=n end end
  if solo then keep={} end;solo=false;showing=true;show(#keep==0);I.UI.setMode('Interface',{windows=keep})
end
-- NGLA up to 1.2.1 knows nothing of Cyrodiil. Its map gives way like the game's own. Its compass would point at places of Morrowind, and only its own setting can switch that off: that is done while the
-- player is here and undone outside, also in the next game if this one ended here. Whoever switches it on again by hand keeps it.
local OLD=storage.playerSection('SettingsNGLACompass');local note=storage.playerSection('CypMapHeld');local free=false
local function hold()
  if note:get('compass') then
    if not here() or not allowed or not I.NGLA then note:set('compass',false);OLD:set('enabled',true) elseif OLD:get('enabled')~=false then note:set('compass',false);free=true end
  elseif allowed and not free and here() and I.NGLA and I.NGLA.version==1 and OLD:get('enabled')~=false then note:set('compass',true);OLD:set('enabled',false) end
end
local marks={} -- as the full NGLA was told: id -> true
local function pass(t) if allowed or not I.NGLA or not I.NGLA.mark then return end;I.NGLA.mark(t);marks[t.id]=true end
local ours
function host.onFrame()
  hold();if not showing then tries=0 return end
  gone=I.UI.getMode()=='Interface' and 0 or gone+1;if gone>3 then tries=0;mine=false;close() return end
  wait=wait+1 -- a map window that belongs to another mod only goes away when the menu is opened anew without it
  if wait>=4 and tries<3 and gone==0 then tries=tries+1;wait=0;if I.UI.isWindowVisible('Map') then mine=true;I.UI.setMode();I.UI.setMode('Interface',{windows=keep}) end end
end
-- what map.lua gives to the game
function host.finish(script)
  local F,N=script.interface,require('scripts.cyrodiil.map_places');local mark,unmark=F.mark,F.unmark;ours={}
  local function set(t) mark(t);local m={id=t.id,name=t.name,land=t.land or 'cyrodiil',x=t.x,y=t.y,world=t.world,color=t.color};ours[t.id]=m;pass(m) end
  local function drop(id) unmark(id);ours[id]=nil;if marks[id] and I.NGLA and I.NGLA.unmark then I.NGLA.unmark(id) end;marks[id]=nil end
  F.version=2;F.mark=set;F.unmark=drop;script.eventHandlers.CypMap_Mark=set;script.eventHandlers.CypMap_Unmark=drop
  F.enable=function(yes) allowed=yes~=false;if allowed then return end;close();for _,m in pairs(ours) do pass(m) end end
  F.isOn=function() return allowed end
  F.isKnown=function(id) local n=N[id];return n~=nil and F.isVisited(n,'cyrodiil') end -- id: the number of Oblivion's map marker, or the name of a city
  script.eventHandlers.UiModeChanged=onMode
  local load,save=script.engineHandlers.onLoad,script.engineHandlers.onSave
  script.engineHandlers.onSave=function() local d=save();d.told=marks;return d end
  script.engineHandlers.onLoad=function(d)
    if d and d.known then -- up to 0.7.7 there was Oblivion's paper map, which knew what the player had been near
      local v={};for id,yes in pairs(d.known) do if yes and N[id] then v['cyrodiil:'..N[id]:lower()]=true end end
      d={visited=v,lastExteriors=d.last and {cyrodiil={x=d.last.x,y=d.last.y,yaw=0}} or {}}
    end
    marks=d and d.told or {};ours={};for _,m in ipairs(d and d.marks or {}) do ours[m.id]={id=m.id,name=m.name,land=m.land,x=m.x,y=m.y,world=m.w,color=m.color} end
    load(d)
  end
  return script
end
return host
