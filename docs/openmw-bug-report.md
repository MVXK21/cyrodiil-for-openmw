# Draft bug report for OpenMW (not sent)

**Crash on first entry into another exterior worldspace: unsynchronised access to ResourceSystem::mResourceManagers**

Version: 0.51.0, Windows, release build. The same code is in master (checked 22 December 2026).

`CellPreloader` regularly queues an `UpdateCacheItem`, which runs `ResourceSystem::updateCache()` on a `WorkQueue` thread and iterates `mResourceManagers`.
When the player enters an exterior worldspace for the first time, `RenderingManager::getWorldspaceChunkMgr()` creates its terrain and object paging
on the main thread and calls `ResourceSystem::addResourceManager()`, a plain `push_back` on the same vector. If the vector reallocates while the
worker iterates it, the worker reads freed memory.

- Symptom: access violation (null read) in the worker thread, or occasionally the game hangs without using the CPU.
- Crash address in the official 0.51.0 Windows build: `openmw.exe+0x272a16` (loop over the vector, virtual call on a null pointer).
- Seen in every run when teleporting from Morrowind to a TES4 worldspace about one second after the game starts, with a large resource cache.
  Still happens with the navigator, distant terrain, cell preloading, the physics thread or the Lua thread switched off.
- Not seen when teleporting between places of Morrowind's own worldspace, because no manager is added then.

Possible fix: guard `mResourceManagers` with a mutex, or let `updateCache()` iterate over a copy taken under a lock.
