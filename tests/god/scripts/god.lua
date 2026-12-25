-- god mode for every test character (the user's idea): falls, bandits and arrests must not end a test. tests/run.sh and tests/pictures.ps1 add it to each run
local debug=require('openmw.debug');local told
return{engineHandlers={onUpdate=function() if not debug.isGodMode() then debug.toggleGodMode();if not told then told=true;print('CYP god mode',debug.isGodMode()) end end end}}
