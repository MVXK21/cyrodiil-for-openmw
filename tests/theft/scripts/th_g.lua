-- Takes one loose thing in every room of list.lua, beside whoever owns it if they are there, and notes owner, bag and bounty. Then the game is saved: tests/stolen.py reads in the save what counts as stolen.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local L=require('scripts.list');local k,step,t,last=1,0,-9,{0,0}
local function num(o) return ('000000'..(tostring(o.id):match('0x(%x+)') or '')):sub(-6):lower() end
local function find(e) for _,ty in ipairs{'Miscellaneous','Ingredient','Potion','Armor','Weapon','Ammunition','Book'} do for _,o in ipairs(world.players[1].cell:getAll(types['ESM4'..ty])) do if num(o)==e[4] then return o end end end end
return{eventHandlers={ThSaid=function(d) local e=L[d[1]];print('GT',e[1],'|',e[3],'|',e.note or '','| in the bag +'..(d[2]-last[1]),'| bounty +'..(d[3]-last[2]),'|',d[4]);last={d[2],d[3]} end},
engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end;local e=L[k]
 if not e then if k<900 then k=1000;print('GT saving');p:sendEvent('ThSave') end return end
 if step==0 then p:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',e[2])),util.vector3(e[5]+50,e[6]+50,e[7]+10),{onGround=true});step,t=1,-3 return end
 if step==1 then local o=find(e);if not o then e.note='NOT FOUND' else local who={};for _,a in ipairs(world.activeActors) do if a.type==types.NPC and a.cell==p.cell then who[#who+1]=a.recordId end end
   e.note=(o.owner.recordId and 'owned' or 'free')..', here: '..(#who>0 and table.concat(who,' ') or 'nobody');o:activateBy(p) end;step,t=2,-1 return end
 p:sendEvent('ThTell',k);k=k+1;step,t=0,-.4 end}}
