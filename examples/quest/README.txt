EXAMPLE QUEST FOR CYRODIIL: STARRY HEART OF NIRN

A small errand in Leyawiin. Talk to Steady-Hand, near the arrival point of  coc "Leyawiin".
It is meant to be copied: use it as you like.

INSTALL  Add this folder as a "data=" line, then enable both files below the mod's own:
           CyrodiilExampleQuest.omwaddon
           CyrodiilExampleQuest.omwscripts

HOW IT WORKS
  1. A person of the mod gets lines. CyrodiilExampleQuest.omwaddon is an ordinary Morrowind plugin with CyrodiilNPCs.omwaddon as a master. Its
     dialogue is limited to the actor ID  CYP_ped_00615d_15.  Open it in OpenMW-CS to see everything; make.py writes the same file with comments.
  2. A new character. The plugin holds the record (CYX_wades_softly), and scripts/cyrodiil_example/place.lua puts them into the world once per
     save. Morrowind plugins cannot place anything in Oblivion's worlds themselves.

GOOD TO KNOW
  - The people of the mod are created when the player first comes near, about two cells away. Before that, a script cannot find them.
  - Their IDs, names, faces and places are fixed. All are listed in the converter, data/numbers/cast.txt and spawns.txt.
  - Guards and enemies (CYP_bandit_07 ...) share one record in many places: lines for them are said by all of them.
  - One line for a whole guild: ask for "Local CYP_mages = 1" (also CYP_fighters, CYP_legion, CYP_temple, CYP_moth). See README.txt of the mod.
  - Use a prefix of your own for new records. CYP_ belongs to the mod, CYX_ to this example.
