-- Shops. A merchant sells what is in a chest that belongs to them and stands out of sight, as in Oblivion. What is in it comes from Oblivion's lists and
-- the player's level, and changes every three days. What the player sells stays with the merchant. Gold, spells, training and repairs are in the records.
local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util')
local D=require('scripts.cyrodiil.objects_data');local fill=require('scripts.cyrodiil.loot')
local RESTOCK=3*86400;local shops,timer={},0 -- by the merchant's record: the chest, and when it was filled
local ready=types.Container.records['cyo_box_chest']~=nil and D.shops
local function stock(a,goods,level)
  local id=a.recordId;local s=shops[id];local now=world.getGameTime()
  if s and s.box:isValid() and s.box.cell and s.box.cell==a.cell and now-s.time<RESTOCK then return end
  if s and s.box:isValid() and s.box.count>0 then s.box:remove() end
  local box=world.createObject('cyo_box_chest',1);box.owner.recordId=id;box:teleport(a.cell,a.position-util.vector3(0,0,20000))
  local add={};for _,g in ipairs(goods) do fill(add,g[1],math.abs(g[2]),level,0,true) end
  for item,n in pairs(add) do world.createObject(item,n):moveInto(types.Container.content(box)) end
  shops[id]={box=box,time=now}
end
local function onUpdate(dt)
  timer=timer+dt;if not ready or timer<1 then return end;timer=0
  local p=world.players[1];if not p then return end
  for _,a in ipairs(world.activeActors) do local g=D.shops[a.recordId]
    if g and not types.Actor.isDead(a) then stock(a,g,types.Actor.stats.level(p).current) end end
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,shops=shops} end,onLoad=function(d) shops=d and d.shops or {};timer=1 end}}
