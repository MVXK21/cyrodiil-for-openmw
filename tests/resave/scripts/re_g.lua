-- a save from before 0.7.6: are the enemies who were placed already exchanged, do shops have the new stock, are things owned? Made for a save on the road to Bruma (Debug12 or 14 of 31 December)
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local T=0x023777;local L={{'here'},{'road A',T,36611,123180,9800},{'road B',T,3377,118993,12000},{'road C',T,17324,79578,3000},{'shop',0x02c160,17,150,200},{'inn',0x027d60,-217,60,-600},{'Cheydinhal',T,118408,90935,7386}};local k,t,out=0,-12,false
local function look(w) local p=world.players[1];local n={};local new,old,dun,all=0,0,0,0
 for _,a in ipairs(world.activeActors) do local r,l=a.recordId:match('^cyp_(%a+)_l(%d+)_');if r then new=new+1;n[#n+1]=r..l..' health '..math.floor(types.Actor.stats.dynamic.health(a).base)..(types.Actor.isDead(a) and ' dead' or '') elseif a.recordId:find('^cyp_bandit_%d') or a.recordId:find('^cyp_marauder_%d') then old=old+1;n[#n+1]='OLD '..a.recordId..(types.Actor.isDead(a) and ' dead' or '') end
  if a.recordId:find('^cyp_ped_') then all=all+1;if types.NPC.record(a).race=='dark elf' then dun=dun+1 end end end
 local goods='';if not p.cell.isExterior then for _,c in ipairs(p.cell:getAll(types.Container)) do if c.recordId=='cyo_box_chest' and c.owner.recordId then goods=goods..' '..c.owner.recordId..':'..#types.Container.content(c):getAll() end end end
 print('GT',w,'level',types.Actor.stats.level(p).current,'new enemies',new,'old',old,'|',table.concat(n,', '),'| goods',goods,'| passers-by',all,'Dunmer',dun) end
return{eventHandlers={ReWake=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end},engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if k>0 and not out then look(L[k][1]);p:sendEvent('RePic','r'..k);out=true;t=-1.5 return end
 k=k+1;out=false;local e=L[k];if not e then p:sendEvent('ReOver');t=-1e9 return end;if not e[2] then t=-1 return end
 local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[2]));p:teleport(e[2]==T and world.getExteriorCell(math.floor(e[3]/4096),math.floor(e[4]/4096),c) or c,util.vector3(e[3],e[4],e[5]),{onGround=true});t=-6 end}}
