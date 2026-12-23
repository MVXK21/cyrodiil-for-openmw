local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local core=require('openmw.core');local I=require('openmw.interfaces')
local last,t,done='',0,true
return{engineHandlers={onUpdate=function(dt)
 if I.UI.getMode() then I.UI.setMode() end
 local c=tostring(self.cell.id);if c~=last then last=c;t=0;done=false end
 t=t+dt;if done or t<1.8 then return end;done=true
 local p=self.position;local ok,h=pcall(core.land.getHeightAt,p,self.cell)
 local up=nearby.castRay(p+util.vector3(0,0,140),p+util.vector3(0,0,3000),{ignore=self})
 print(string.format('COC %-26s z %.0f above land %.0f roof %s hp %.0f',self.cell.name,p.z,ok and p.z-h or -9999,up.hit and string.format('%.0f',up.hitPos.z-p.z) or 'none',require('openmw.types').Actor.stats.dynamic.health(self).current))
end}}
