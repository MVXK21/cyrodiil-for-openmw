local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types');local core=require('openmw.core');local P=require('scripts.gt_pos')
local t,i,pre,tried=0,0,nil,{}
local function short(x) return tostring(x):match('%x+$'):sub(-6) end
local function W(p) local a,b=core.weather.getCurrent(p.cell),core.weather.getNext(p.cell);return (a and a.recordId or '-')..'>'..(b and b.recordId or '-') end
local function say(l,p) print('GT',l,short(p.cell.worldSpaceId),short(p.cell.id),p.cell.name,p.position,'actors',#world.activeActors,'wx',W(p)) end
local function gate(p) local best,bd
  for dx=-1,1 do for dy=-1,1 do local c=world.getExteriorCell(p.cell.gridX+dx,p.cell.gridY+dy,p.cell)
   for _,o in ipairs(c:getAll(types.ESM4Door)) do if types.ESM4Door.isTeleport(o) then local dc=types.ESM4Door.destCell(o);if dc and dc.isExterior and dc.worldSpaceId~=p.cell.worldSpaceId then local d=(o.position-p.position):length();if not bd or d<bd then best,bd=o,d end end end end end end
  if not best then print('GT no gate near') return end
  p:teleport(best.cell,best.position+util.vector3(0,0,20));print('GT gate',best.recordId,'dist',math.floor(bd));best:activateBy(p) end
local steps={
 {1,function(p) for i=1,#world.cells do local x=world.cells[i];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end
   p:teleport(world.getExteriorCell(math.floor(P.x/4096),math.floor(P.y/4096),world.getCellById(pre..P.cell)),util.vector3(P.x,P.y,P.z),{onGround=true}) end},
 {9,function(p) say('start',p) end},{10,gate},{16,function(p) say('through',p) end},{17,gate},{23,function(p) say('back',p) end},
 {24,function(p) pcall(function() core.weather.changeWeather('ashlands region',core.weather.records['ashstorm']) end) end},{29,function(p) say('after forced ashstorm',p) end},
 {30,function(p) world.advanceTime(14) end},{36,function(p) say('14h later',p) end}}
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p then return end
 while steps[i+1] and t>steps[i+1][1] do i=i+1;local ok,e=pcall(steps[i][2],p);if not ok then print('GT err',i,e) end end end}}
