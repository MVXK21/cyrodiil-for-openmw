# Cyrodiil for OpenMW (working title)

Builds Oblivion's Cyrodiil as a playable land in OpenMW, on your own PC, from your own copies of the games. Trees, creatures and people come from
Tamriel Data and Project Cyrodiil. There are no Oblivion quests. Nothing from any game or mod is included here.

**Not released yet: this is a developer version.**

## You need
- Windows, Python 3.10 or newer
- The Elder Scrolls IV: Oblivion (not Remastered), English, patched to 1.2.0.416
- Morrowind with Tribunal and Bloodmoon, English
- OpenMW 0.51.0
- [Tamriel Data (HD)](https://www.nexusmods.com/morrowind/mods/59927) 26.08 and [Project Cyrodiil](https://www.nexusmods.com/morrowind/mods/44922) 26.09a, unpacked

## Build
```
python build.py setup
python build.py
```
`setup` finds the folders and writes `settings.ini`; fill in by hand what it misses. The second command checks versions, builds for a few minutes and
creates `Play Leyawiin.bat`. The game gets its own profile in `play/`; your OpenMW settings, mods and saves are not touched.

The files it makes contain data from your copy of Oblivion. Do not share them.

## For developers
- `tools/collide.py` building shapes, `build_trees.py` the world, `build_npcs.py` people and creatures, `palette.py` which plant grows where
- `data/versions.json` tested game versions and the expected result; `treelift.json`, `treesize.json` measured plant heights (`tools/treebase.py`)
- `src/` handwritten scripts that are copied into the result
- `tools/clipcheck.py` and `tools/raytest.py` look for trees inside buildings; `tests/run.sh` runs the in-game tests
