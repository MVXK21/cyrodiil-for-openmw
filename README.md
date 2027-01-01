# Cyrodiil: Starry Heart of Nirn

**An open-world conversion of Cyrodiil for OpenMW, inspired by the First Pocket Guide to the Empire.**

This is a converter. It turns your own copy of Oblivion into a normal mod folder for OpenMW: Cyrodiil as a playable land, planted and peopled with
Tamriel Data and Project Cyrodiil, with ships from Ebonheart, shops, trainers, simple dialogue, usable things, and a map with search, tracking and compass. There are no Oblivion quests. Nothing from any game is included here, and from other mods only the pictures of the compass (see [License](#license)).

The result is meant as a foundation. It is the same for everybody, fits into any load order, and leaves lighting, weather looks, fonts, textures
and settings to the player's own mods.

**New here? [HOW TO INSTALL.txt](HOW%20TO%20INSTALL.txt) explains everything step by step: converting, installing, and what to do if something goes wrong.**

> **Work in progress, shared for feedback.** There is no release to download yet. The converter works on the author's PC, but has not been
> tried on another one, and things will still change. Ideas, questions and problems are welcome under
> [Issues](https://github.com/MVXK21/cyrodiil-for-openmw/issues). Please do not post game files or the finished mod there.

## You need
- Windows, 64-bit Python 3.10 or newer, about 4 GB of free memory and 4 GB of free disk space
- The Elder Scrolls IV: Oblivion (not Remastered), English, version 1.2.0.416 **with Shivering Isles**, such as the Game of the Year edition.
  Nothing from Shivering Isles is used, but the expansion brings its own `Oblivion.esm`, and this release was made with that one
- Morrowind with Tribunal and Bloodmoon, English, and OpenMW 0.51.0 or 0.52.0
- [Tamriel Data (HD)](https://www.nexusmods.com/morrowind/mods/59927) 26.08 and [Project Cyrodiil](https://www.nexusmods.com/morrowind/mods/44922) 26.09a, installed

These versions matter: other ones would give a different world, so the converter refuses them. The models in the Tamriel Data folder are checked too.
`--allow-untested` goes on anyway, and marks the mod as unofficial unless it comes out the same. Another OpenMW version does not change the mod;
0.51.0 and 0.52.0 were tried, and the note about 0.52.0 can be ignored.

## Convert
```
python build.py setup
python build.py
```
`setup` finds the folders and writes `settings.ini`; fill in by hand what it misses. If your mods are listed in an `openmw.cfg` outside
`Documents\My Games\OpenMW`, add its path: `python build.py setup "D:\My mods\openmw.cfg"`. The second command makes the folder `Cyrodiil`.
Its README.txt tells how to install it. `python build.py profile` also makes a separate test profile with only the required mods.

The mod contains data from your copy of Oblivion. Do not share it: share the converter.

## One download, one result
The download is the same file everywhere, and it makes the same mod for everybody. At the end the converter compares every file of the mod with the
release and says so; anything else is marked as unofficial. The test tools (`tests/`, `testtools/`, `*.ps1`) are only in the GitHub repository.

## For developers
- `python build.py package` packs the committed converter into the zip that is offered on every site
- `tools/collide.py` building shapes, `build_trees.py` the world, `build_items.py` what the player can use, services of people, `build_npcs.py` people and creatures, `build_assets.py` Oblivion's models and textures, `build_map.py` paints the map of Cyrodiil and lists its places, `palette.py` with `data/palette.json` which plant grows where
- `tools/reach.py` which worlds, interiors and records belong to Cyrodiil, `numbering.py` the permanent record numbers, `release.py` the official or unofficial mark
- `examples/quest/` a small working quest for modders to copy
- `data/numbers/` the lists behind those numbers, and the people and what stands where: append only, never sort or shorten them. `data/meshes.json` the Tamriel Data models the result depends on
- After a change that is meant to alter the result: raise `release` in `data/versions.json`, `python build.py`, `python build.py accept`, and build again.
  `python tests/compare_worlds.py OLD_FOLDER NEW_FOLDER` shows what changed and stops if a permanent number did
- `tools/travelers.py` the people on the roads; `data/roads.txt` the map they walk by, traced from the painted roads with `tools/roads.py` (developers only: needs numpy, Pillow and two other projects of the author)
- `tools/council.py` the Emperor and the Elder Council: rebuilds two faces from Oblivion's own numbers, turns its sitting pose into one for Morrowind's people; `data/council.txt` who sits there
- `data/talk.txt` what people say, easy to read and to add to; `tools/talk.py` turns it into dialogue
- `data/versions.json` tested game versions and the expected result; `treelift.json`, `treesize.json` measured plant heights (`tools/treebase.py`)
- `src/mod/` handwritten scripts that go into the mod; `src/testprofile/` is only for the test profile
- `src/mod/scripts/cyrodiil/ngla/` and its pictures are copies of the author's [NGLA Map and Tracking Overhaul](https://github.com/MVXK21/NGLA-Map-and-Tracking-Overhaul), made by `tools/sync_ngla.py`: change them there. Only `edition.lua` and `host.lua` belong here
- `tools/unclip.py` finds every plant that runs through something built, and with `-fix` a cure for it (`data/unclip.json`); `tools/doors.py` does the same for doors hidden by a wall (`data/doors.json`)
- `tests/audit.py` checks a finished mod folder without using any code of the converter; `tests/run.sh` runs the in-game tests, `tests/modlist.py` runs one inside a copy of a big mod list

## License
[MIT](LICENSE), for everything in this repository: the converter, its scripts and the example quest. It does not cover the mod the converter makes,
which contains data from Bethesda's Oblivion, nor Tamriel Data and Project Cyrodiil, which belong to their authors.

The compass is based on *Horizontal Compass* by Valcule. Its pictures in `src/mod/textures/cyrodiil/ngla/compass/` are used with credit under Valcule's
permissions, not under MIT. The map of Cyrodiil itself is never part of a download: the converter paints it from your own Oblivion, and it should not be shared either.
