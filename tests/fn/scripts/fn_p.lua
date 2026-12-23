local core=require('openmw.core');local nearby=require('openmw.nearby');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local util=require('openmw.util')
local t0,i,pos=nil,1,{}
local steps={
{1,function() core.sendGlobalEvent('FnGo',{92704,-145200,300}) end},
{9,function() local st=nearby.findPath(self.position,self.position+util.vector3(-900,700,0));print('FN path status',st,'success=',nearby.FIND_PATH_STATUS.Success)
  for _,a in ipairs(nearby.actors) do pos[a.id]=a.position end end},
{15,function() local m,n=0,0;for _,a in ipairs(nearby.actors) do if pos[a.id] and a~=self.object then n=n+1;if (a.position-pos[a.id]):length()>30 then m=m+1 end end end;print('FN walkers moved',m,'of',n) end},
{16,function() core.sendGlobalEvent('FnDoor') end},
{20,function() core.sendGlobalEvent('FnWhere','inside') end},
{21,function() core.sendGlobalEvent('FnDoor') end},
{25,function() core.sendGlobalEvent('FnWhere','back outside');types.Player.sendMenuEvent(self,'FnSave') end},
{31,function() types.Player.sendMenuEvent(self,'FnLoad') end}}
return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n
 while steps[i] and n-t0>steps[i][1] do local ok,e=pcall(steps[i][2]);if not ok then print('FN step',i,e) end;i=i+1 end end,
 onLoad=function() i=1;t0=nil;steps={{6,function() core.sendGlobalEvent('FnWhere','6s after load') end}};print('FN loaded save at',self.cell.id,self.position,'actors',#nearby.actors) end,onSave=function() return{} end}}
