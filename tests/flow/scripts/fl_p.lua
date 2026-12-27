-- Pictures of running water, moths and butterflies from four sides, two each, a moment apart: they must differ (pictures.ps1 -name flow -secs 170, then tests/differ.py)
local core=require('openmw.core');local I=require('openmw.interfaces');local camera=require('openmw.camera');local util=require('openmw.util')
-- name, cell, where it is, distance, height of the camera above it
local L={{'river',0x5fc6,33495,13787,2532,900,350},{'pond',0x5fc6,89747,92761,5449,900,350},{'cavefall',0x1662f,874,-2914,-619,450,60},{'butterfly',0x5fc6,92931,2927,1744,420,120},{'butterflytwo',0x5fc6,50006,9781,2163,420,120},{'moth',0x302f0,22,-265,60,220,30}}
local S,t,i,t0={},9,1,nil;local function add(d,f) S[#S+1]={t,f};t=t+d end
for _,l in ipairs(L) do local n,c,x,y,z,far,up=(table.unpack or unpack)(l)
 add(6,function() camera.setMode(camera.MODE.FirstPerson);core.sendGlobalEvent('FlGo',{x,y-math.min(far,300),z+up,c,0}) end)
 for k=0,3 do local a=k*math.pi/2;local dx,dy=math.sin(a),math.cos(a)
  add(.5,function() camera.setMode(camera.MODE.Static);camera.setStaticPosition(util.vector3(x-dx*far,y-dy*far,z+up));camera.setYaw(a);camera.setPitch(math.atan2(up,far)) end)
  for _,m in ipairs{'a','b'} do add(.77,function() print('TRY PICTURE '..n..k..m) end) end end end
add(1,function() print('TRY over') end)
return{engineHandlers={onUpdate=function(dt) if I.UI.getMode() then I.UI.setMode() end;t0=(t0 or 0)+dt;while S[i] and t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end}}
