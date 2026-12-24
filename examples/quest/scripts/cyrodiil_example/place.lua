-- Puts our own character into Leyawiin. A Morrowind-format plugin cannot place anything in Oblivion's worlds, so a global script does it:
-- once per save, when the player is close. To place somebody else, change these four lines.
local WHO='CYX_wades_softly'
local WORLD='01c31b'                      -- Leyawiin: last six digits of the world's number (0x3c, Cyrodiil itself, is '00003c')
local X,Y,Z=93900,-144100,120             -- the console shows where you stand: player->GetPos x, and y, and z
local FACING=math.rad(200)
local world=require('openmw.world');local util=require('openmw.util')
local placed,timer=false,0
local function onUpdate(dt)
  timer=timer+dt;if placed or timer<1 then return end;timer=0
  local p=world.players[1];local cell=p and p.cell
  -- the front part of a number depends on the load order, so compare only the end
  if not cell or not cell.isExterior or ('000000'..(tostring(cell.worldSpaceId):match('%x+$') or '')):sub(-6):lower()~=WORLD then return end
  if (p.position-util.vector3(X,Y,Z)):length()>8000 then return end
  local there=world.getExteriorCell(math.floor(X/4096),math.floor(Y/4096),cell) -- the cell of the same world at that place
  world.createObject(WHO,1):teleport(there,util.vector3(X,Y,Z),{rotation=util.transform.rotateZ(FACING),onGround=true})
  placed=true
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{placed=placed} end,onLoad=function(d) placed=d and d.placed or false end}}
