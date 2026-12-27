-- "Dynamic Sounds Phoenix" plays looping background sounds in rooms, such as whispers in temples. Cells of Cyrodiil have no region, on which it fails outdoors, before it
-- ends the sound of the room: it would go on for ever, whatever the music volume. So what of it still plays a second after the player has come outdoors is ended here.
local ambient=require('openmw.ambient');local core=require('openmw.core');local self=require('openmw.self');local vfs=require('openmw.vfs')
local files={};for f in vfs.pathsWithPrefix('sounds/dynamicsounds/') do files[#files+1]=f end
if #files==0 then return{} end
local here,old,t
local function onFrame()
  local c=self.cell;if not c then return end
  local k=tostring(c.isExterior and c.worldSpaceId or c.id)
  if k~=here then here=k;old=nil
    if c.isExterior and k:find('FormId') then old={};t=0;for _,f in ipairs(files) do if ambient.isSoundFilePlaying(f) then old[#old+1]=f end end end end
  if not old then return end
  t=t+math.min(core.getRealFrameDuration(),.1);if t<1 then return end
  for _,f in ipairs(old) do if ambient.isSoundFilePlaying(f) then ambient.stopSoundFile(f) end end;old=nil
end
return{engineHandlers={onFrame=onFrame}}
