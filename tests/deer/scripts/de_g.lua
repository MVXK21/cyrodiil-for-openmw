-- How do creatures walk? The player stands near some, de_c.lua writes down where every creature is 20 times a second; tests/deer.py reads the log.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
local L={{-116300,22400,9400},{-41200,117000,9000}};local t,i=0,0
local M=require('scripts.de_m') -- a number there sets Natural Wildlife's 'Flee Speed multiplier' for this run
return{eventHandlers={Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end},engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if M and i==0 then for _,n in ipairs{'SettingsGlobalNaturalWildlife'} do require('openmw.storage').globalSection(n):set('FleeSpeedMultiplier',M) end end;if not p or t<(i==0 and 3 or 40) then return end;t=0;i=i+1;local e=L[i];if not e then print('TRY over');core.quit();return end
 p:teleport(world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x5fc6))),util.vector3(e[1],e[2],e[3]),{onGround=true});print('GT place',i) end}}
