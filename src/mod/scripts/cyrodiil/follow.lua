-- Tells travel.lua whether somebody follows the player.
local I=require('openmw.interfaces');local core=require('openmw.core');local self=require('openmw.self')
return{eventHandlers={CypFollowing=function(player)
  local yes;I.AI.forEachPackage(function(p) if (p.type=='Follow' or p.type=='Escort') and p.target==player then yes=true end end)
  if yes then core.sendGlobalEvent('CypFollower',self.object) end end}}
