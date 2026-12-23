CYRODIIL FOR OPENMW @VERSION@

This folder was made on your PC from your own copy of Oblivion. It contains Bethesda's data: please do not share or upload it.
To give it to somebody else, send them the converter.

NEEDS
  Morrowind with Tribunal and Bloodmoon, OpenMW @OPENMW@
  Tamriel Data @TD@
  Project Cyrodiil @PC@

INSTALL
  1. Add this folder to OpenMW like any other mod (a "data=" line, or your mod manager).
  2. Enable CyrodiilWorld.esm and place it directly below Bloodmoon.esm.
     It must be one of the first 254 files in the load order, or OpenMW stops with "FormId with mContentFile > 0xFE".
     Do not move it later: saves depend on its place.
  3. Enable, anywhere below Tamriel_Data.esm and Cyr_Main.esm:
       CyrodiilNPCs.omwaddon
       Cyrodiil.omwscripts           people and creatures
       CyrodiilWeather.omwscripts    regional weather for Cyrodiil. Leave it out if another mod decides the weather there.
  4. OpenMW only opens Oblivion's models if settings.cfg contains:
       [Models]
       load unsupported nif files = true
  Distant terrain and object paging are recommended, but the choice is yours.

This mod changes no lighting, weather looks, fonts or textures of your game. To replace one of its models or textures, load yours after it.

GETTING THERE
  There is no travel connection yet. Open the console and type for example:  coc "Leyawiin"

  Other names: Bruma, Bravil, Cheydinhal, Chorrol, Skingrad, Kvatch, City of Anvil, and "Imperial City, Market District"
  (also Talos Plaza District, Temple District, Elven Gardens District, Arboretum, Green Emperor Way, Arcane University, Arena District, Prison District).

SEEING FURTHER (optional, costs performance)
  Cyrodiil has high mountains and long views. If land ends in empty sky or distant hills look bare, raise these in settings.cfg:
       [Camera]   viewing distance = 120000            (from Bruma about 200000)
       [Terrain]  object paging min size = 0.04        (smaller shows more distant trees)

FOR MODDERS
  CyrodiilWorld.esm is a TES4-format master. Oblivion's own records keep their Oblivion form IDs; records added by the converter start at 0x800000.
  Those added numbers are NOT final yet and will change until version 1.0.
