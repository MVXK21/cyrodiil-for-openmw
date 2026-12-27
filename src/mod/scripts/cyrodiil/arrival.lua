-- People are placed when the player enters a place (spawner.lua). Nobody should see them appear, so the screen stays black until they are there. It covers the
-- world only, like the game's own fading, not the display.
local ui=require('openmw.ui');local util=require('openmw.util');local core=require('openmw.core');local self=require('openmw.self')
local FADE,LONGEST=.35,6;local black,here,spot,ready,t
local function shade(a)
  if not black then black=ui.create{layer='FadeToBlack',type=ui.TYPE.Image,props={relativeSize=util.vector2(1,1),resource=ui.texture{path='white'},color=util.color.rgb(0,0,0),alpha=a}}
  else black.layout.props.alpha=a;black:update() end
end
local function clear() if black then black:destroy();black=nil end end
local function onFrame(dt)
  local c=self.cell;if not c then return end
  local k=tostring(c.isExterior and c.worldSpaceId or c.id);local v=self.position
  local hop=math.abs(v.x-28672)<25000 and math.abs(v.y-63424)<25000 and 130 or 6000 -- the doors between the districts of the Imperial City lead only a few steps on, but to people who were resting (crowd.lua)
  if k~=here or c.isExterior and (v-spot):length()>hop then
    if k:find('FormId') then shade(1);ready,t=false,0;core.sendGlobalEvent('CypArrived',self.object) else clear() end end
  here,spot=k,v;if not black then return end
  t=t+math.min(core.getRealFrameDuration(),.1) -- a long halt while everything loads does not count
  if not ready then if t>LONGEST then ready=true;t=0 end
  elseif t<FADE then shade(1-t/FADE) else clear() end
end
return{engineHandlers={onFrame=onFrame,onLoad=function() here=nil end},eventHandlers={CypReady=function() if black and not ready then ready=true;t=0 end end}}
