-- The Mages Guild's teleportation: the head of each hall sends the player to any other hall for a flat fee. Morrowind's own travel window always haggles, so
-- a list of our own takes its place for these people. The rest is as with Morrowind's guild guides: the screen fades and the sound of mysticism plays.
local P=require('scripts.cyrodiil.places');local I=require('openmw.interfaces');local ui=require('openmw.ui');local util=require('openmw.util');local core=require('openmw.core')
local self=require('openmw.self');local async=require('openmw.async');local types=require('openmw.types');local ambient=require('openmw.ambient')
local v2=util.vector2;local FEE=100;local root,black,start,step,to;local L=core.l10n('CyrodiilMap')
local function close() if root then root:destroy();root=nil end end
local function text(t,color,event)
  return{template=I.MWUI.templates.textNormal,props={text=t,textColor=color},events=event and {mouseClick=async:callback(event)} or nil} end
local function pad(x) return{template=I.MWUI.templates.padding,content=ui.content{x}} end
local function open(id)
  close();local gold=types.Actor.inventory(self):countOf('gold_001');local l={pad(text(L('guild'))),{template=I.MWUI.templates.interval}}
  local order={};for k,g in pairs(P.guides) do if k~=id then order[#order+1]={k,g.name} end end;table.sort(order,function(a,b) return a[2]<b[2] end)
  for _,g in ipairs(order) do l[#l+1]=pad(gold>=FEE and text(g[2]..'  -  '..FEE..' '..L('gold'),util.color.rgb(.88,.79,.6),function() to=g[1];close();I.UI.setMode();step=1;start=core.getRealTime() end)
    or text(g[2]..'  -  '..FEE..' '..L('gold'),util.color.rgb(.45,.4,.32))) end
  l[#l+1]={template=I.MWUI.templates.interval};l[#l+1]=pad(text(L('have')..': '..gold))
  l[#l+1]=pad({template=I.MWUI.templates.box,events={mouseClick=async:callback(close)},content=ui.content{pad(text(' '..L('cancel')..' '))}})
  root=ui.create{layer='Windows',template=I.MWUI.templates.boxSolidThick,props={relativePosition=v2(.5,.45),anchor=v2(.5,.5)},content=ui.content{pad({type=ui.TYPE.Flex,props={},content=ui.content(l)})}}
end
local function onMode(d)
  if d.newMode=='Travel' and d.arg and P.guides[d.arg.recordId] then local id=d.arg.recordId;I.UI.removeMode('Travel');open(id)
  elseif d.newMode~='Dialogue' and d.newMode~='Travel' then close() end
end
local function shade(a) if not black then black=ui.create{layer='Notification',type=ui.TYPE.Image,props={relativeSize=v2(1,1),resource=ui.texture{path='white'},color=util.color.rgb(0,0,0),alpha=a}} else black.layout.props.alpha=a;black:update() end end
local function onFrame()
  if not step then return end;local t=core.getRealTime()-start
  if step==1 then shade(math.min(1,t/.6));if t>.6 then step=2;start=core.getRealTime();ambient.playSound('mysticism cast');core.sendGlobalEvent('CypGuildAsk',{player=self.object,to=to}) end
  elseif step==2 then if t>.25 then step=3;core.sendGlobalEvent('CypGuildGo') end
  elseif step==3 then if t>.6 and self.cell and not self.cell.isExterior then step=4;start=core.getRealTime() end
  elseif t<.8 then shade(1-t/.8) else black:destroy();black=nil;step=nil end
end
return{engineHandlers={onFrame=onFrame},eventHandlers={UiModeChanged=onMode}}
