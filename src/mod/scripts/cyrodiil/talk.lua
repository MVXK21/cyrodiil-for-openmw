-- Topics anybody would think of asking about. All others are learned by hearing them, as usual. The lines themselves are in CyrodiilNPCs.omwaddon.
local self=require('openmw.self');local core=require('openmw.core');local types=require('openmw.types')
local ASK={'Background','latest rumors','little advice','little secret','Cyrodiil','Imperial City','shops in town','food and drink','rent a room'}
local HOME={['01c318']='Bruma',['01c319']='Bravil',['01c31a']='Anvil',['01c31b']='Leyawiin',['01c31c']='Cheydinhal',['01c31d']='Skingrad',['03633e']='Chorrol',['032afe']='Kvatch'}
local known,timer={},0
local function learn(t) if known[t] then return end;known[t]=true;if core.dialogue.topic.records[t] then types.Player.addTopic(self,t) else print('CYP no topic',t) end end
return{engineHandlers={onSave=function() return{known=known} end,onLoad=function(d) known=d and d.known or {} end,
  onUpdate=function(dt)
    timer=timer+dt;if timer<1 then return end;timer=0;local c=self.cell;if not c or not tostring(c.id):find('FormId') and not(c.isExterior and tostring(c.worldSpaceId):find('FormId')) then return end
    for _,t in ipairs(ASK) do learn(t) end
    local h=c.isExterior and HOME[('000000'..(tostring(c.worldSpaceId):match('0x(%x+)') or '')):sub(-6):lower()];if h then learn(h) end
  end}}
