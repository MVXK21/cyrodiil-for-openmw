-- Shops. A merchant sells what is in a chest that belongs to them and stands out of sight, as in Oblivion. What is in it depends on the trade (stock.lua, made from
-- data/stock.txt): some things are always there, suits of armor are complete, the rest is drawn anew every three days, nothing twice. Better things come with the player's
-- level. What the player sells stays with the merchant. Gold, spells, training and repairs are in the records.
local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util')
local S=require('scripts.cyrodiil.stock');local RESTOCK=3*86400;local VERSION=2;local shops,timer={},0 -- by the merchant's record: the chest, when it was filled, and by which version
local ready=types.Container.records['cyo_box_chest']~=nil
local lists={}
local function read(text) local l=lists[text];if not l then l={};for lv,id,n in text:gmatch('(%d+),([^,;]+),(%d+)') do l[#l+1]={tonumber(lv),id,tonumber(n)} end;lists[text]=l end;return l end
local function choose(kit,level) -- thing -> how many
  local have={};local function add(id,n) have[id]=math.max(have[id] or 0,n) end
  for id,n in kit.core:gmatch('([^,;]+),(%d+)') do add(id,tonumber(n)) end
  for _,s in ipairs(kit.sets) do local l,n=S.sets[s],0;for i,x in ipairs(l) do if x[1]<=level+1 then n=i end end
    for i in pairs({[1]=true,[n]=true,[n>3 and math.random(2,n-1) or n]=true}) do if l[i] then for _,e in ipairs(read(l[i][2])) do add(e[2],e[3]) end end end end
  for _,p in ipairs(kit.picks) do local l={};for _,e in ipairs(read(S.pools[p[1]])) do if e[1]<=level+1 and not have[e[2]] then l[#l+1]=e end end
    for _=1,math.min(p[2],#l) do local e=table.remove(l,math.random(#l));add(e[2],e[3]==1 and 1 or math.random(math.ceil(e[3]/2),e[3])) end end
  if kit.rare and math.random(4)==1 then local pools={};for n in kit.rare:gmatch('[^,]+') do pools[#pools+1]=n end -- now and then a single piece from Morrowind
    local l=read(S.pools[pools[math.random(#pools)]]);local e=l[math.random(#l)];if e[1]<=level+1 then add(e[2],1) end end
  return have
end
local function stock(a,kit,level)
  local id=a.recordId;local s=shops[id];local now=world.getGameTime()
  if s and s.v==VERSION and s.box:isValid() and s.box.cell and s.box.cell==a.cell and now-s.time<RESTOCK then return end
  if s and s.box:isValid() and s.box.count>0 then s.box:remove() end
  local box=world.createObject('cyo_box_chest',1);box.owner.recordId=id;box:teleport(a.cell,a.position-util.vector3(0,0,20000))
  for ids,n in pairs(choose(kit,level)) do for item in ids:gmatch('[^+]+') do
    local ok,err=pcall(function() world.createObject(item,n):moveInto(types.Container.content(box)) end);if not ok then print('CYP cannot sell',item,err) end end end
  shops[id]={box=box,time=now,v=VERSION}
end
local function onUpdate(dt)
  timer=timer+dt;if not ready or timer<1 then return end;timer=0
  local p=world.players[1];if not p then return end
  for _,a in ipairs(world.activeActors) do local k=S.who[a.recordId]
    if k and not types.Actor.isDead(a) then stock(a,S.kits[k],types.Actor.stats.level(p).current) end end
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,shops=shops} end,onLoad=function(d) shops=d and d.shops or {};timer=1 end}}
