-- Every inn: is the bed refused before, open after paying, and are the doors open? Can one walk from the innkeeper to the bed?
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local P=require('scripts.cyrodiil.places');local D=require('scripts.cyrodiil.objects_data');local SP=require('scripts.cyrodiil.spawns');local list,k,t,s,bed,door={},0,-9.45,0
local where={};for key,l in pairs(SP) do for id,x,y,z in l:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),[^,]+,%a%d*') do if P.inns[id:lower()] and #key==6 then where[id:lower()]={tonumber(key,16),util.vector3(tonumber(x),tonumber(y),tonumber(z)+10)} end end end
for id in pairs(P.inns) do list[#list+1]=id end;table.sort(list);local ok,bad,used=0,0,nil
local function num(o) return ('000000'..tostring(o.id):match('0x(%x+)')):sub(-6):lower() end
local function findBed(id) for _,b in ipairs(P.inns[id].beds) do for _,o in ipairs(world.players[1].cell:getAll(types.ESM4Furniture)) do if num(o)==b then return o end end end end
return{eventHandlers={Mode=function(m) used=m end},engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
  if s==0 then k=k+1;local id=list[k];if not id then print('GT inns',ok,'bad',bad);print('GT finished');s=99 return end;local w=where[id];p:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',w[1])),w[2],{onGround=true});s=1;t=-2.2
  elseif s==1 then bed=findBed(list[k]);used=nil;if bed then bed:activateBy(p) end;s=2;t=-.5
  elseif s==2 then local before=used;world.mwscript.getGlobalVariables(p)[P.inns[list[k]].room]=1;p:sendEvent('Shut');bef=before;s=3;t=-1.2
  elseif s==3 then used=nil;if bed then bed:activateBy(p) end;s=4;t=-.5
  elseif s==4 then local id=list[k];local good=not bed or bef==nil and used=='Rest';if good then ok=ok+1 else bad=bad+1 end;local l=0;for _,d in ipairs(P.inns[id].doors) do if D.locks[d] then l=l+1 end end
    print('GT',good and 'fine' or 'BAD',id,p.cell.name,bed and 'bed in this room set' or 'beds on another floor','before',bef,'after',used,'locked doors',l);if bed then p:sendEvent('Path',{id,bed.position}) end;p:sendEvent('Shut');s=0;t=-.4 end end}}
