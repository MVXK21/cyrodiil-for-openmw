local world=require('openmw.world');local util=require('openmw.util');local S={{22400,-70000},{-21000,-18000},{-12000,-71000},{150000,40000},{60000,190000}}
return{eventHandlers={Early=function(k) local s=S[(k-1)%#S+1];local p=world.players[1];print('EARLY',k,p.cell.name,'to',s[1],s[2])
 p:teleport('',util.vector3(s[1],s[2],3000),{onGround=true}) end}}
