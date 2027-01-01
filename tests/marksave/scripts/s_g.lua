-- The guild marks in a save from before 0.7.7. First run: a few halls are visited and the game is saved. Second run, from that save: do those who stand there already carry their mark?
-- Run by tests/marksave.sh
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
local L={{0x02d4bb}};local k,t,loaded,seen=0,-4,false,{};local H=require('scripts.halls')
local function look(w) local n,m,l=0,0,{};for _,a in ipairs(world.activeActors) do if a.recordId:find('^cyp_') then n=n+1;local s=world.mwscript.getLocalScript(a);local was=seen[a.id];local v
  if s then for _,g in ipairs{'mages','fighters','legion','temple','moth'} do local ok,x=pcall(function() return s.variables['cyp_'..g] end);if ok and x==1 then v=g end end end
  if v then m=m+1 end;l[#l+1]=a.recordId..'='..tostring(v)..(loaded and not was and ' NEW' or '');if not loaded then seen[a.id]=true end end end
 print('GT',loaded and 'loaded' or 'first',w,'people',n,'marked',m,table.concat(l,' ')) end
return{engineHandlers={onSave=function() return{seen=seen} end,onLoad=function(d) loaded=true;seen=d and d.seen or {};k=0;t=-4 end,
 onUpdate=function(dt) t=t+dt;local p=world.players[1];if t<0 or not p then return end
 if k>0 and H[k] then look(H[k][2]) end;k=k+1;local h=H[k];t=-4
 if h then p:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',h[1])),util.vector3(h[3],h[4],h[5]),{onGround=true})
 elseif k==#H+1 then if loaded then print('GT over') else print('GT saving');p:sendEvent('MsSave') end end end}}
