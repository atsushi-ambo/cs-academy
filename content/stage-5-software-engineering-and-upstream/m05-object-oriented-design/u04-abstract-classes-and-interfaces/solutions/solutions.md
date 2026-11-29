# Practice solutions

## `Storage`

`Storage` lists the four promises as abstract methods, so Python refuses to create it, or any subclass that leaves one open. The two concrete methods use only those four, so every implementation gets them for free. `copy_to` calls keys once, then load and save once per key. Time includes those backend operations. Its auxiliary space includes the O(n) key list and one value at a time, up to O(b) bytes when the largest loaded value has b bytes. This excludes data saved in the destination.

## `MemoryStorage`

`MemoryStorage` fills in the four promises and keeps a dict per object. Save, load, and delete take O(1) average time. `keys()` sorts, so it takes O(n log n) time and O(n) space.

## `FileStorage`

The class inherits from nothing. It matches the interface only by having the same four methods, which is duck typing. Save, load, and delete validate the key before using it as a filename. The lesson assumes a private app directory without symlinks or untrusted writers. Reading b bytes takes O(b) time and space, and writing them takes O(b) time. UTF-8 text mode with `newline=""` preserves line endings. For n directory entries and k valid files, keys() uses O(n + k log k) time and O(n) extra space, treating names and file checks as bounded.

## `CachedStorage`

The wrapper holds a backend and calls only `save`, `load`, `delete`, and `keys`, so it works with a memory storage, a file storage, a test fake, or another wrapper. It writes through, so the backend stays the source of truth. A miss is not cached, so a value saved later is still found. A cache hit takes O(1) time. The cache uses O(k) space for k cached keys.

## Next practice

Write a `Notifier` interface with a console and a fake test implementation, then pass the fake to a function that sends alerts. LeetCode Explore "Design" problems such as LRU Cache and Design Hit Counter use the same idea of a small class with a clear interface.
