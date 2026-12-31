-- The player has killed the Emperor. As when somebody dies whom Morrowind's prophecy needs, the game says what that means, in a window of its own, and only once. council.lua asks for it.
-- The world stands still meanwhile. None of the game's own menus is opened for it, because maps and other windows would come up with them, ours and those of other mods.
local I=require('openmw.interfaces');local ui=require('openmw.ui');local util=require('openmw.util');local core=require('openmw.core');local input=require('openmw.input')
local L=core.l10n('CyrodiilMap');local v2=util.vector2;local WAIT,TAG=2.5,'CyrodiilDoom' -- seconds, until he has fallen
local due,root,since=nil,nil,0
local function close() -- not by the blow that was meant for him
  if not root or core.getRealTime()-since<1.2 then return end;root:destroy();root=nil;core.sendGlobalEvent('Unpause',TAG) end
local function line(t) return{template=I.MWUI.templates.textParagraph,props={text=t,size=v2(440,0),textAlignH=ui.ALIGNMENT.Center}} end
local function pad(x) return{template=I.MWUI.templates.padding,content=ui.content{x}} end
local function open()
  core.sendGlobalEvent('Pause',TAG);since=core.getRealTime();local gap={template=I.MWUI.templates.interval}
  root=ui.create{layer='Notification',template=I.MWUI.templates.boxSolidThick,props={relativePosition=v2(.5,.45),anchor=v2(.5,.5)},
    content=ui.content{pad(pad{type=ui.TYPE.Flex,props={arrange=ui.ALIGNMENT.Center},content=ui.content{line(L('doom1')),gap,line(L('doom2')),gap,gap,{template=I.MWUI.templates.textNormal,props={text=L('anykey'),textColor=util.color.rgb(.55,.5,.4)}}}})}}
end
local function onFrame()
  if not due or core.isWorldPaused() or I.UI.getMode() then return end
  due=due-math.min(core.getRealFrameDuration(),.1);if due<=0 then due=nil;open() end
end
return{engineHandlers={onFrame=onFrame,onKeyPress=function(k) if k.code~=input.KEY.Escape then close() end end,onMouseButtonPress=close,onControllerButtonPress=close,
  onSave=function() return{due=due or root and .1 or nil} end,onLoad=function(d) due=d and d.due;core.sendGlobalEvent('Unpause',TAG) end},
 eventHandlers={CypDoom=function() due=WAIT end}}
