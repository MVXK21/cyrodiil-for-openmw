-- Background sounds of another mod (Dynamic Sounds Phoenix) must end when the player leaves a room for Cyrodiil. Also pictures of Kvatch, twice each, to see whether fire moves.
-- Run with: pictures.ps1 -name quiet -sound (records to tests/_run/NAME/sound.wav instead of the speakers)
local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local vfs=require('openmw.vfs');local ambient=require('openmw.ambient');local P=require('scripts.cyrodiil.places')
local K;for _,t in ipairs(P.temples) do if t.name=='Kvatch' then K=t end end
local S,t,i,t0={},14,1,nil;local function add(d,f) S[#S+1]={t,f};t=t+d end
local function say(n) local l={};for f in vfs.pathsWithPrefix('sounds/dynamicsounds/') do if ambient.isSoundFilePlaying(f) then l[#l+1]=f end end
 print('GT',n,'time',math.floor(t0*10)/10,self.cell.name,self.cell.isExterior and tostring(self.cell.worldSpaceId) or 'room','playing',#l,table.concat(l,' ')) end
local function go(n,e,yaw) add(9,function() core.sendGlobalEvent('QuGo',e) end);add(1.2,function() say(n);print('TRY PICTURE '..n:gsub('%W','')..'a') end);add(1,function() print('TRY PICTURE '..n:gsub('%W','')..'b') end) end
local here={K.x,K.y,K.z+5,K.cell}
go('gate',{-145700,-12700,11700,0x71f7f,true,.6});go('gate2',{-145700,-13300,11700,0x71f7f,true,3.8});go('front',here);go('chapel',{0,0,50,'Kvatch, Chapel of Akatosh',true});go('front again',here);go('land',{-145054,-26960,7520,0x23777,true,3.14});go('chapel again',{0,0,50,'Kvatch, Chapel of Akatosh',true});go('land again',{-145054,-26960,7520,0x23777,true,3.14})
add(1,function() print('GT finished');print('TRY over') end)
local start,asked;local function resume() local n=core.getRealTime();start=start or n
  if core.isWorldPaused() then if n-start>8 and not asked then asked=true;print('TRY CLICK 640 375 resume') end;if n-start>20 then core.sendGlobalEvent('Resume') end elseif asked then asked=nil;start=1e9;print('TRY DONE resume') end end
return{engineHandlers={onFrame=function() resume() end,onUpdate=function(dt) if I.UI.getMode() then I.UI.setMode() end;t0=(t0 or 0)+dt;while S[i] and t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end}}
