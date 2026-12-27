-- Pictures of flames, three each, a moment apart: they must differ (pictures.ps1 -name fire, then compare NAMEa, b, c)
local core=require('openmw.core');local I=require('openmw.interfaces');local camera=require('openmw.camera');local util=require('openmw.util')
-- name, cell, where the flame is, which side to look from
local L={{'campsmoke',0x23777,-145054,-27136,7473,0,-1},{'hearth',0x27d5c,5,467,-651,0,-1},{'medium',0x2b729,-152,34,27,1,0},{'large',0x1498e,5862,-2659,6144,0,-1},{'torchsmoke',0x7ba0,-13398,68215,1448,1,0},{'torch',0xa7ea,-60137,1254,8886,0,-1},{'white',0x2fb2c,-321,62,283,0,-1},{'arcane',0x53843,36848,45785,3083,0,-1}}
local S,t,i,t0={},9,1,nil;local function add(d,f) S[#S+1]={t,f};t=t+d end
for _,l in ipairs(L) do local n,c,x,y,z,sx,sy=(table.unpack or unpack)(l)
 add(5,function() camera.setMode(camera.MODE.FirstPerson);core.sendGlobalEvent('FiGo',{x+sx*160,y+sy*160,z,c,math.atan2(-sx,-sy)}) end)
 add(.4,function() camera.setMode(camera.MODE.Static);camera.setStaticPosition(util.vector3(x+sx*160,y+sy*160,z+40));camera.setYaw(math.atan2(-sx,-sy));camera.setPitch(.1) end)
 for _,k in ipairs{'a','b','c'} do add(.77,function() print('TRY PICTURE '..n..k) end) end end
add(1,function() print('TRY over') end)
return{engineHandlers={onUpdate=function(dt) if I.UI.getMode() then I.UI.setMode() end;t0=(t0 or 0)+dt;while S[i] and t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end}}
