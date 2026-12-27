-- Up to 0.6 every walled city was a land of its own. Now it stands in the open country, at the same coordinates, and the old lands are empty. A save from then has people, and what
-- the player left lying about, in the old lands, and perhaps the player as well: all of it is brought over, once. Who still gets there, by a Mark spell of that time, is brought over too.
local world=require('openmw.world');local core=require('openmw.core');local types=require('openmw.types')
local O=require('scripts.cyrodiil.cities');local FILE='CyrodiilWorld.esm'
local KINDS={types.NPC,types.Creature,types.Container};for _,k in ipairs({'Miscellaneous','Ingredient','Potion','Book','Weapon','Armor','Clothing','Apparatus','Light','Lockpick','Probe','Repair','Activator'}) do KINDS[#KINDS+1]=types[k] end
local todo={}
local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function country(x,y) return world.getExteriorCell(x,y,world.getCellById(core.getFormId(FILE,O.country))) end
local function bring(land)
  local l,n=O.lands[land],0;local any=world.getCellById(core.getFormId(FILE,l.cell))
  for x=l[1],l[3] do for y=l[2],l[4] do local ok,old=pcall(world.getExteriorCell,x,y,any)
    if ok and old then for _,k in ipairs(KINDS) do for _,o in ipairs(old:getAll(k)) do
      if o.type~=types.Player and o.count>0 then local good,err=pcall(function() local p=o.position;o:teleport(country(math.floor(p.x/4096),math.floor(p.y/4096)),p,{rotation=o.rotation}) end)
        if good then n=n+1 else print('CYP cannot bring over',o.recordId,err) end end end end end end end
  if n>0 then print('CYP brought over from the old land',land,n) end
end
local function onUpdate()
  local p=world.players[1];local c=p and p.cell;if not c then return end
  local here=c.isExterior and num(c.worldSpaceId)
  if here and O.lands[here] and tostring(c.worldSpaceId):find('FormId') then
    todo[here]=nil;bring(here);local v=p.position;p:teleport(country(math.floor(v.x/4096),math.floor(v.y/4096)),v,{rotation=p.rotation});return end
  local land=next(todo);if land then todo[land]=nil;bring(land) end
end
local function all() todo={};for l in pairs(O.lands) do todo[l]=true end end
return{engineHandlers={onUpdate=onUpdate,onInit=all, -- new to a save, or a new game, where there is nothing to bring
  onSave=function() local l={};for k in pairs(todo) do l[k]=true end;return{version=1,todo=l} end,
  onLoad=function(d) todo=d and d.todo or {} end}}
