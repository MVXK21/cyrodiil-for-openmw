-- Has anybody in the cities fallen through the ground, or been lifted onto something? Compares everybody with the list. Works with old releases as well (their cities are lands of their own)
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local L=require('scripts.list');local OPEN=core.contentFiles.has('CyrodiilWorld.esm') and pcall(require,'scripts.cyrodiil.cities')
local i,t,n,bad,miss=0,-9,0,0,0;local function id(x) return core.getFormId('CyrodiilWorld.esm',x) end
return{engineHandlers={onUpdate=function(dt) t=t+dt;if t<0 then return end;local p=world.players[1]
 if i>0 and L[i] then for _,e in ipairs(L[i]) do local best;for _,a in ipairs(world.activeActors) do if a.recordId==e[1] then local d=(a.position-util.vector3(e[2],e[3],a.position.z)):length();if d<500 and (not best or d<best[1]) then best={d,a} end end end
   if best then n=n+1;local h=best[2].position.z-e[4];if math.abs(h)>110 then bad=bad+1;print(('GT %s %06x listed %d %d %d, stands %d'):format(e[1],L[i].land,e[2],e[3],e[4],best[2].position.z)) end else miss=miss+1 end end end
 i=i+1;local e=L[i];if not e then print('GT finished, open',OPEN,'seen',n,'at another height',bad,'not found',miss);t=-1e9;return end
 local q=e[1];p:teleport(world.getExteriorCell(math.floor(q[2]/4096),math.floor(q[3]/4096),world.getCellById(id(OPEN and 0x023777 or e.cell))),util.vector3(q[2],q[3],q[4]+30));t=-6 end}}
