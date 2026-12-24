-- Stands for a mod that replaces the map window for good, as map mods do.
local I=require('openmw.interfaces');local ui=require('openmw.ui');local util=require('openmw.util');local w
I.UI.registerWindow('Map',function() if not w then w=ui.create{layer='Windows',type=ui.TYPE.Text,props={text='OTHER MAP',textSize=40,textColor=util.color.rgb(1,0,0),position=util.vector2(300,200)}} end end,function() if w then w:destroy();w=nil end end)
return{interfaceName='OtherMap',interface={open=function() return w~=nil end}}
