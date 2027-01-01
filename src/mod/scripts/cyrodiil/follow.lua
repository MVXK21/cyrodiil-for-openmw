-- Tells travel.lua whether somebody follows the player, and crowd.lua whether somebody has nothing to do that would be missed.
local I=require('openmw.interfaces');local core=require('openmw.core');local self=require('openmw.self')
local BUSY={Combat=true,Pursue=true,Follow=true,Escort=true};local map=require('scripts.cyrodiil.ngla.actor').eventHandlers -- what the map asks before a fast travel; no script of its own on everybody
return{eventHandlers={CypMap_Survey=map.CypMap_Survey,CypFollowing=function(player)
  local yes;I.AI.forEachPackage(function(p) if (p.type=='Follow' or p.type=='Escort') and p.target==player then yes=true end end)
  if yes then core.sendGlobalEvent('CypFollower',self.object) end end,
 CypMayRest=function() local busy;I.AI.forEachPackage(function(p) if BUSY[p.type] then busy=true end end);if not busy then core.sendGlobalEvent('CypRests',self.object) end end}}
