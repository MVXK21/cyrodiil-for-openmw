-- Oblivion's paper map of Cyrodiil in place of the game's map window, which only knows Morrowind. In Morrowind that window stays as it is.
-- Drag to move the map, wheel or buttons to zoom. Places appear when the player has been near them. A mod with a map of its own can switch this one
-- off with  require('openmw.interfaces').CyrodiilMap.enable(false)
local D=require('scripts.cyrodiil.map_data');local I=require('openmw.interfaces');local ui=require('openmw.ui');local util=require('openmw.util')
local self=require('openmw.self');local async=require('openmw.async');local storage=require('openmw.storage');local core=require('openmw.core')
local v2=util.vector2;local DIR,PW,PH='textures/menus/map/world/',2048,1676;local NEAR,MAX=3000,2 -- below 1676 the picture is black
local set=storage.playerSection('SettingsCyrodiilMap');local L=core.l10n('CyrodiilMap')
I.Settings.registerPage{key='CyrodiilMap',l10n='CyrodiilMap',name='page',description='page_text'}
I.Settings.registerGroup{key='SettingsCyrodiilMap',page='CyrodiilMap',l10n='CyrodiilMap',name='group',permanentStorage=true,settings={
  {key='on',renderer='checkbox',name='on',description='on_text',default=true},{key='all',renderer='checkbox',name='all',description='all_text',default=false}}}
local allowed,known,last,timer=true,{},nil,1
local root,canvas,title,frame,scale,offset,big,full,mine,tries,wait,gone,keep=nil,nil,nil,nil,nil,nil,false,false,false,0,0,0,{}
local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function here() local c=self.cell;return c and (tostring(c.id):find('FormId') or c.isExterior and tostring(c.worldSpaceId):find('FormId')) end
local function wanted() return allowed and set:get('on')~=false and here() end
local tex={};local function texture(n) tex[n]=tex[n] or ui.texture{path=DIR..n..'.dds'};return tex[n] end
local paper=ui.texture{path=DIR..'cyrodiil_resized.dds',offset=v2(0,0),size=v2(PW,PH)}
local function on(x,y) return v2((x-D.left)/(D.right-D.left)*D.width,(D.top-y)/(D.top-D.bottom)*D.height) end -- in pixels of the picture
local function clamp() offset=v2(math.max(frame.x-PW*scale,math.min(0,offset.x)),math.max(frame.y-PH*scale,math.min(0,offset.y))) end
local function least() return math.max(frame.x/PW,frame.y/PH) end
local function call(f) return async:callback(f) end
local function name(t) if title and title.props.text~=t then title.props.text=t;root:update() end end
local show
local function close() if root then root:destroy();root=nil end end
local function pictures()
  local o={{type=ui.TYPE.Image,props={resource=paper,size=v2(PW*scale,PH*scale)}}};local all=set:get('all')
  local function sign(p,t,size,label) local q=on(p.x,p.y)*scale
    o[#o+1]={type=ui.TYPE.Image,props={resource=texture(t),position=q,anchor=v2(.5,.5),size=v2(size,size)},events={focusGain=call(function() name(label) end),focusLoss=call(function() name('Cyrodiil') end)}} end
  for _,p in ipairs(D.places) do if all or p.known or known[p.id] then sign(p,'world_map_icon_'..p.sign,p.sign=='city' and 30 or 24,p.name) end end
  if last then sign(last,'world_map_marker_you_are_here',32,L('you')) end
  return ui.content(o)
end
local function redraw() clamp();canvas.props.position=offset;canvas.props.size=v2(PW*scale,PH*scale);canvas.content=pictures();root:update() end
local function zoom(f)
  local new=math.max(least(),math.min(MAX,scale*f));if new==scale then return end
  local mid=(frame*.5-offset)/scale;scale=new;offset=frame*.5-mid*scale;redraw()
end
local function button(t,f) return{template=I.MWUI.templates.box,props={},content=ui.content{{template=I.MWUI.templates.padding,content=ui.content{{template=I.MWUI.templates.textNormal,props={text=' '..t..' '}}}}},events={mouseClick=call(f)}} end
function show()
  close();local s=ui.layers[ui.layers.indexOf('Windows')].size;local pos
  if full then frame=v2(math.floor(math.min(s.x*.94,s.y*.86*PW/PH)),0);frame=v2(frame.x,math.floor(frame.x*PH/PW));pos=v2((s.x-frame.x)/2,s.y*.03)
  else frame=v2(math.floor(s.x*.36),math.floor(s.y*.32));pos=v2(s.x*.63-6,8) end
  scale=full and least() or math.max(least(),.55);local m=last and on(last.x,last.y) or v2(PW/2,PH/2);offset=frame*.5-m*scale;clamp()
  local grab
  canvas={type=ui.TYPE.Widget,props={position=offset,size=v2(PW*scale,PH*scale)},content=pictures(),events={
    mousePress=call(function(e) if e.button==1 then grab={e.position,offset} end end),mouseRelease=call(function() grab=nil end),
    mouseMove=call(function(e) if grab and e.button==1 then offset=grab[2]+(e.position-grab[1]);clamp();canvas.props.position=offset;root:update() end end)}}
  title={template=I.MWUI.templates.textNormal,props={text='Cyrodiil'}}
  root=ui.create{layer='Windows',template=I.MWUI.templates.boxSolidThick,props={position=pos},content=ui.content{{type=ui.TYPE.Flex,props={},content=ui.content{
    {type=ui.TYPE.Widget,props={size=v2(frame.x,26)},content=ui.content{
      {type=ui.TYPE.Flex,props={horizontal=true,position=v2(6,3)},content=ui.content{title}},
      {type=ui.TYPE.Flex,props={horizontal=true,relativePosition=v2(1,0),anchor=v2(1,0)},content=ui.content{
        button('-',function() zoom(1/1.35) end),button('+',function() zoom(1.35) end),button(L(full and 'small' or 'large'),function() full=not full;big=full;show() end)}}}},
    {type=ui.TYPE.Widget,props={size=frame},content=ui.content{canvas}}}}}}
end
local function onMode(d)
  if d.newMode~='Interface' then if not mine then tries=0;close() end return end
  mine=false;if tries>0 or not wanted() then return end;tries=1;wait=0;gone=0
  keep={};for _,n in pairs(I.UI.getWindowsForMode('Interface')) do if n~='Map' and I.UI.isWindowVisible(n) then keep[#keep+1]=n end end
  full=big or #keep==0;show();I.UI.setMode('Interface',{windows=keep})
end
local function onFrame()
  if not root then tries=0 return end
  gone=I.UI.getMode()=='Interface' and 0 or gone+1;if gone>3 then tries=0;mine=false;close() return end
  wait=wait+1 -- a map window that belongs to another mod only goes away when the menu is opened anew without it
  if wait>=4 and tries<3 and gone==0 then tries=tries+1;wait=0;if I.UI.isWindowVisible('Map') then mine=true;I.UI.setMode();I.UI.setMode('Interface',{windows=keep}) end end
end
local function onUpdate(dt)
  timer=timer+dt;if timer<.5 then return end;timer=0
  local c=self.cell;if not c or not c.isExterior or not D.worlds[num(c.worldSpaceId)] or not here() then return end
  last={x=self.position.x,y=self.position.y}
  for _,p in ipairs(D.places) do if not known[p.id] and math.abs(p.x-last.x)<NEAR and math.abs(p.y-last.y)<NEAR then known[p.id]=true end end
end
return{interfaceName='CyrodiilMap',interface={version=1,enable=function(yes) allowed=yes~=false;if not allowed then close() end end,isKnown=function(id) return known[id]==true end},
  engineHandlers={onUpdate=onUpdate,onFrame=onFrame,onMouseWheel=function(v) if root then zoom(v>0 and 1.2 or 1/1.2) end end,
    onSave=function() return{version=1,known=known,last=last} end,onLoad=function(d) known=d and d.known or {};last=d and d.last end},
  eventHandlers={UiModeChanged=onMode}}
