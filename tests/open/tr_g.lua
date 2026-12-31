local storage=require('openmw.storage');local world=require('openmw.world');local I=require('openmw.interfaces')
local s=storage.globalSection('SettingsCyrodiilTravelers');s:set('debugLog',true);s:set('approachChance',85);s:set('maxTravelers',12);s:set('maxGroups',6)
return{eventHandlers={TrList=function() local o={};for _,a in ipairs(world.activeActors) do if I.CyrodiilTravelers.isTraveler(a) then o[#o+1]=a end end;world.players[1]:sendEvent('TrAre',o) end}}
