CYRODIIL: STARRY HEART OF NIRN @VERSION@ (for OpenMW)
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
It replaces one file of Tamriel Data, meshes/sky/r/xsky_deer01.kf, whose deer ran by jerks. For that, its folder has to come after Tamriel Data's.

GETTING THERE
  By ship: Marcus Vantinel stands at the docks of Ebonheart, where other ships land, and offers the journey to the Waterfront of the Imperial City
  under "Travel". He waits at the Waterfront to bring you back. Those who follow you come along.
  Between cities: the head of every Mages Guild hall, and of the Arcane University, sends you to any other hall for 100 gold.
  Divine Intervention takes you to the temple of the nearest city in Cyrodiil. Almsivi Intervention does not work there. Mark and Recall do.
  Or open the console and type for example:  coc "Leyawiin"

OPEN CITIES
  Every city stands in the open country: walk in through its gates, or levitate over its walls. In the Imperial City open arches lead from
  district to district and out to the bridges, and one can walk on top of its walls. Only the tunnel to the Waterfront still has a door.
  Saves from before 0.7 go on working: whoever and whatever is in a city comes along when you load one.
  People travel on the roads: patrols of the Legion, traders you can buy from, pilgrims, farmers, mages and sellswords, 180 of them with names of
  their own. They set out where you cannot see them, pass through towns or stop at one, and are fewer at night. How many there are can be changed
  under Options, Scripts, "Cyrodiil Travelers".
  In the White-Gold Tower the Emperor, Uriel Septim VII, sits on his throne from 8 to 20 o'clock, and from 10 to 14 the Elder Council meets at the
  round table below him. The great door to the hall stands open from 8 to 20 and is locked at night. Whoever is killed there stays dead.
  In the Imperial City the people you cannot see from where you are rest (switched off) until you could.

  Other names: Bruma, Bravil, Cheydinhal, Chorrol, Skingrad, Kvatch, City of Anvil, and "Imperial City, Market District"
  (also Talos Plaza District, Temple District, Elven Gardens District, Arboretum, Green Emperor Way, Arcane University, Arena District, Prison District).

SEEING FURTHER (optional, costs performance)
  Cyrodiil has high mountains and long views. If land ends in empty sky or distant hills look bare, raise these in settings.cfg:
       [Camera]   viewing distance = 120000            (from Bruma about 200000)
       [Terrain]  object paging min size = 0.04        (smaller shows more distant trees)

USING THINGS
  Chests, sacks and drawers open with Oblivion's loot, loose items can be taken, plants give ingredients, beds let you rest.
  Innkeepers let rooms: 10 gold for a day. Their guest doors are open for you then, and any guest bed is yours.
  Containers that Oblivion marks for it fill up again after four months, as in Morrowind. What you put in stays.
  Locked doors and chests: use them with the right key in your bag, with a lockpick in your bag (better skill, better odds), or with an Open spell
  selected. Keys are often carried by the people they belong to. Armor and clothes have Oblivion's names, but look like Morrowind's when worn.

THEFT AND JAIL
  Things in shops, guild halls and homes belong to somebody, and taking them is theft. Caves, forts and camps are free.
  Who goes to jail in Cyrodiil comes out of the Imperial City's prison, at least three days later. Stolen goods that a guard takes away, also when
  you pay the fine, lie in the chest called Evidence inside the Bastion. In Morrowind nothing changes.

SHOPS, TRAINERS AND SPELLS
  Who trades, repairs, trains or sells spells in Oblivion does so here, with the same kinds of goods, gold, skills and spells. Stock depends on your
  level and changes every three days. Spells cost and cast as Morrowind works it out. Trainers teach Oblivion's skill first, up to its limit, and two
  others a little.

ENEMIES
  As in Morrowind, a kind of creature only appears once you have reached a certain level, and killed creatures return after three days. Bandits and
  other human enemies are of about your own level when you first meet them, and stay dead.

TALKING
  People greet you and talk about their city, the land, the Emperor and the latest rumors, and know the shops and taverns of their town. The year is
  3E 427, and a forest fire has burned down Kvatch a few months ago. For their race and trade they use Morrowind's own lines.
  The Emperor sits on his throne in the White-Gold Tower by day. He can be killed, and it cannot be mended: the game tells you, and the news travels
  through Cyrodiil in the following two weeks.

MAP
  In Cyrodiil you have a map of the whole land, with search, tracking and a compass: the NGLA Map and Tracking Overhaul, built in.
  M opens it, and a smaller one is in the inventory. Drag to move it, use the wheel to zoom. Click a place, or type its name into the search, to
  track it: up to five at once, and the compass points the way, out of buildings too. A right click sets a pin of your own.
  Options, Scripts, "Cyrodiil Map" has the settings, among them fast travel. It is off by default and then leads to places you have visited.
  In Morrowind nothing changes. If you have the full NGLA and it knows Cyrodiil, it takes over and shows this map itself. NGLA 1.2.1 and older keep
  to Morrowind; their compass is switched off while you are in Cyrodiil.
  The compass is based on Horizontal Compass by Valcule, whose pictures are used with credit.

FOR MODDERS
  CyrodiilWorld.esm is a TES4-format master. It holds Cyrodiil, its cities and every interior you can walk into. Oblivion's realms, the Shivering
  Isles, test worlds and rooms without an entrance are left out.
  The cities are part of world 0x00003C (Tamriel), with Oblivion's numbers for everything in them. Their own worlds (ChorrolWorld and so on) are still
  there but empty, and who gets into one is brought to the same spot in the open country.
  Three places from Oblivion's quests are included without people, free for your own quests: Pale Pass (world 0x0852F9) and Frostfire Glade
  (0x025B2B), which can be walked into, and the Painted World (0x01BB37), which has no open entrance yet.
  Interiors have readable names instead of Oblivion's editor IDs, for example "Bruma, Olav's Tap and Tack" (coc takes them too). Their numbers are
  Oblivion's.
  These numbers and names stay the same in later releases, and a number that is no longer used is never given to something else:
    0x000000-0x7FFFFF  Oblivion's own records, with their Oblivion form IDs
    0x800000-0x80FFFF  objects you can place: plants of Tamriel Data (editor ID "PCT_" and its ID there) and a few doors that cannot be opened;
                       "CYA_IC...": passages and walkways of the walls of the Imperial City
    0x810000-0x81FFFF  door types that carry the name of the place behind them (editor ID "CYR_Door_...")
    0x900000-0x9FFFFF  cells of the old city worlds
    0xA00000-0xCFFFFF  added plants, one by one
    CYP_<Oblivion name>        the person who stands for that Oblivion character (some with the number of the placed character at the end)
    CYP_ped_<cell>_<point>     people in the streets, named after a point of Oblivion's path grid
    CYP_EmperorUriel, CYP_Ocato, CYP_council_<n>   the Emperor, the High Chancellor, the councilors (interface CyrodiilCouncil tells who is sitting)
    CYP_trav_<home>_<kind>_<n> people on the roads (interface CyrodiilTravelers tells who is traveling)
    CYP_bandit_00 and so on    enemies, shared by many places
    CYP_guard_<home>_<kind>    soldiers of the Imperial Legion, who guard every city but Anvil
    CYP_captain_ebonheart, CYP_captain_waterfront   the captain, Marcus Vantinel, at either end of the journey
    CYP_emperor_dead           global variable: 0 while the Emperor lives. After his death 1 at once, 2 after a day (the Imperial City knows), 3 after three (the
                               council meets again), 4 after five (all cities), 5 after fourteen (everybody)
    CYP_here                   global variable, 1 while the player is in Cyrodiil. CYP_room_...: 1 while a room is rented
    CYO_<Oblivion name>        items and spells: Oblivion's editor ID (gloves end in _L and _R; a few are called CYO_key_<number> or CYO_s_<number>)
  The people also keep their names, faces and places, and so do the creatures. Their records are in CyrodiilNPCs.omwaddon: make it a master of
  your plugin to give them dialogue. They enter the world when the player first comes near.
  The converter has a small working quest to copy, in examples/quest.
  Everybody belongs to a hidden faction named after their home, for use in dialogue: CYP_home_ and ImperialCity, Leyawiin, Bravil, Cheydinhal, Bruma,
  Chorrol, Skingrad, Kvatch, Anvil, Nibenay or Colovia (countryside east and west). Rank 1 teaches a skill, rank 2 keeps a shop. Our greetings are in
  "Greeting 7", so a quest greeting in 0 to 6 comes first.
  Members of a guild carry a mark besides, a local variable that dialogue can ask for. In the filters of a line choose "Local", the variable and "= 1":
    CYP_mages      Mages Guild: the halls and the Arcane University, 90 people
    CYP_fighters   Fighters Guild, 29
    CYP_legion     Imperial Legion: 39 people with names, among them the captains of the guards, and the soldiers who guard every city but Anvil
    CYP_temple     priests and healers of the Nine Divines, 31
    CYP_moth       priests of the Ancestor Moth, 17
  "Not Local" finds everybody else. Lua reads it with world.mwscript.getLocalScript(person). In OpenMW-CS the members are those with the script
  CYP_mark_mages and so on. The marks are not Morrowind's factions: name the guild in commands like PCRaiseRank "Mages Guild", because without a name
  they mean the faction of the speaker, which is their home.
  To show the player where to go, a player script puts a mark on the map and the compass, and takes it away again:
    require('openmw.interfaces').CyrodiilMap.mark{id='my_quest',name='Fort Nikel',x=-13572,y=66525}
    require('openmw.interfaces').CyrodiilMap.unmark('my_quest')
  color=util.color.rgb(...) is possible too. Only a script removes a mark; the same id again moves it. Global scripts send the player the events
  CypMap_Mark, with the same table, and CypMap_Unmark, with the id. Names and coordinates of all places: scripts/NGLA/lands/cyrodiil/data.lua.
  A map mod can switch ours off with CyrodiilMap.enable(false); marks then go on to the full NGLA if it is there.
  Most countryside cells have no name, so move objects with the cell itself, not its name: an empty name means Morrowind.
  NOT permanent: grass (0xD00000-0xFFFFFF), and where plants stand. A plant that moves to another spot is a new plant.
  Only an official result has these numbers: see the top of this file, or the description of the two plugins.
