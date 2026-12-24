-- Windows and messages for objects.lua.
local I=require('openmw.interfaces');local ui=require('openmw.ui');local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local reading=false
return{eventHandlers={
  CypSay=function(text) ui.showMessage(text) end,
  CypOpenBox=function(box) if box:isValid() then I.UI.setMode('Container',{target=box}) end end,
  CypBed=function(bed) I.UI.setMode('Rest',{target=bed}) end,
  CypOpenBook=function(book) if book:isValid() then reading=true;I.UI.addMode(types.Book.record(book).isScroll and 'Scroll' or 'Book',{target=book}) end end,
  CypLockpicked=function() I.SkillProgression.skillUsed('security',{useType=I.SkillProgression.SKILL_USE_TYPES.Security_PickLock}) end,
  UiModeChanged=function(d) if reading and (d.oldMode=='Book' or d.oldMode=='Scroll') then reading=false;core.sendGlobalEvent('CypClosedBook',self.object) end end}}
