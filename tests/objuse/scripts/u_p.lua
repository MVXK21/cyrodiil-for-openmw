local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local t0,i=nil,1
local G=function(n,a) return function() core.sendGlobalEvent(n,a) end end
local function bag(w) return function() local s={};for _,o in ipairs(types.Actor.inventory(self):getAll()) do if not o.recordId:find('^common') then s[#s+1]=o.recordId..'x'..o.count end end;print('GT bag',w,table.concat(s,' '),'bounty',types.Player.getCrimeLevel(self)) end end
local mode=function(w) return function() print('GT window',w,I.UI.getMode()) end end;local close=function() I.UI.setMode() end
local S,t={},4;local function add(d,f) t=t+d;S[#S+1]={t,f} end
add(0,G('UGo','033370'));add(3,G('UDrops','laboratory'));add(.1,G('URot'))
add(.3,G('UBook'));add(.6,mode('book, not taken'));add(.2,close);add(.4,G('UBookState','closed without taking'));add(.3,G('UBed'));add(.5,mode('bed'));add(.1,close)
add(.3,G('ULockDoor',false));add(.3,G('UDoor','no lockpick'));add(.5,G('UPicks',5));add(.2,G('UDoor','pick, unskilled'))
add(.5,function() types.NPC.stats.skills.security(self).base=100 end);for n=1,8 do add(.35,G('UDoor','picking '..n)) end;add(.3,bag('after picking'))
add(.3,G('ULockDoor',true));add(.2,function() types.NPC.stats.skills.security(self).base=5 end);add(.2,G('UDoor','needs a key'));add(.3,G('UKey'));add(.3,G('UDoor','with the key'));add(1.5,bag('with key'))
add(.2,G('UPlant'));add(.6,bag('after picking a plant twice'));add(.3,G('UGo','033370'));add(1.5,G('UDrops','second visit'));add(.3,function() types.Player.sendMenuEvent(self,'USave') end);add(3,function() types.Player.sendMenuEvent(self,'ULoad') end)
return{eventHandlers={UWhere=function(w) print('GT door',w,'player in',self.cell.name) end},engineHandlers={onSave=function() return{} end,
 onLoad=function() t0=nil;i=1;S={{3,G('UDrops','after loading')},{3.5,bag('after loading')},{4,function() print('GT finished') end}} end,
 onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end}}
