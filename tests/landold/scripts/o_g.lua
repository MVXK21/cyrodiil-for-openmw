local world=require('openmw.world')
return{eventHandlers={Sail=function() world.players[1]:teleport('Imperial City Waterfront',require('openmw.util').vector3(18500,47800,20)) end,
 Who=function() for _,a in ipairs(world.activeActors) do if a.recordId=='cyp_captain_waterfront' then print('TRY captain',a.position) end end
  local n,o=0,0;for _,a in ipairs(world.activeActors) do if a.recordId:find('^pc_m1_guard') then o=o+1 elseif a.recordId:find('^cyp_guard') then n=n+1;print('TRY soldier',a.recordId,a.position) end end;print('TRY guards of Anvil',o,'soldiers',n) end}}
