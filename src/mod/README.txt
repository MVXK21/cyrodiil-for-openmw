CYRODIIL FOR OPENMW @VERSION@
@STATE@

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
       Cyrodiil.omwscripts           people, creatures, and everything you can use: chests, beds, plants, items, locks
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

USING THINGS
  Chests, sacks and drawers open with Oblivion's loot, loose items can be taken, plants give ingredients, beds let you rest.
  Locked doors and chests: use them with the right key in your bag, with a lockpick in your bag (better skill, better odds), or with an Open spell
  selected. Keys are often carried by the people they belong to. Armor and clothes have Oblivion's names, but look like Morrowind's when worn.

FOR MODDERS
  CyrodiilWorld.esm is a TES4-format master. It holds Cyrodiil, its cities and every interior you can walk into. Oblivion's realms, the Shivering
  Isles, test worlds and rooms without an entrance are left out.
  Three places from Oblivion's quests are included without people, free for your own quests: Pale Pass (world 0x0852F9) and Frostfire Glade
  (0x025B2B), which can be walked into, and the Painted World (0x01BB37), which has no open entrance yet.
  These numbers and names stay the same in later releases, and a number that is no longer used is never given to something else:
    0x000000-0x7FFFFF  Oblivion's own records, with their Oblivion form IDs
    0x800000-0x80FFFF  objects you can place: plants of Tamriel Data (editor ID "PCT_" and its ID there) and a few doors that cannot be opened
    0x900000-0x9FFFFF  cells added to the city worlds
    0xA00000-0xCFFFFF  added plants, one by one
    CYP_<Oblivion name>        the person who stands for that Oblivion character (some with the number of the placed character at the end)
    CYP_ped_<cell>_<point>     people in the streets, named after a point of Oblivion's path grid
    CYP_bandit_00 and so on    enemies, shared by many places
    CYO_<Oblivion name>        items: Oblivion's editor ID (gloves end in _L and _R, a few keys are called CYO_key_<number>)
  The people also keep their names, faces and places, and so do the creatures. Their records are in CyrodiilNPCs.omwaddon: make it a master of
  your plugin to give them dialogue. They enter the world when the player first comes near.
  The converter has a small working quest to copy, in examples/quest.
  NOT permanent: grass (0xD00000-0xFFFFFF), and where plants stand. A plant that moves to another spot is a new plant.
  Only an official result has these numbers: see the top of this file, or the description of the two plugins.
