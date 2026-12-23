local world=require('openmw.world');local util=require('openmw.util');local pre
local S={{-21000,-18000,3000},{92704,-145200,300,'08fd42'},{95176,-105448,3000,'005fc6'},{31904,69831,3700,'01bd35'},{-68217,5145,6863,'00a787'}}
return{eventHandlers={Fps=function(k) local s,p=S[k],world.players[1]
 if not pre then for i=1,#world.cells do local x=world.cells[i];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
 pcall(function() world.mwscript.getGlobalVariables(p).gamehour=12 end)
 local c=s[4] and world.getExteriorCell(math.floor(s[1]/4096),math.floor(s[2]/4096),world.getCellById(pre..s[4])) or ''
 p:teleport(c,util.vector3(s[1],s[2],s[3]),{onGround=true}) end}}
