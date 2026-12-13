# Design cloud file storage (chunking and delta sync)

## Why this matters

Cloud drives sync gigabytes of files across laptops and phones over metered networks. Content-addressed chunking, delta sync, and clean metadata/block separation make sync fast, bandwidth-efficient, and safe against offline conflicts.

## Sync architecture

```text
Desktop Client (Chunker + SHA-256)
   |-- 1. Ask missing hashes & commit version --> Metadata Service --> Relational Metadata DB
   \-- 2. Upload only missing chunks          --> Block Service    --> Immutable Object Storage (S3/GCS)
```

## Key design decisions

- **Content-addressed blocks**: Hashing each chunk with SHA-256 enables automatic cross-version and cross-file deduplication.
- **Delta sync**: Only blocks absent from the server's hash set are uploaded, turning a small edit in a large file into a tiny transfer.
- **Metadata vs block split**: Keep mutable paths, permissions, and version pointers in a transactional DB; keep large immutable bytes in object storage.
- **Conflict preservation**: When both client and server advance from `base_version`, fork a conflicted copy rather than silently overwriting a user's work.

## Common mistakes

- Storing raw file blobs inside the relational metadata database.
- Re-uploading the entire file when only one chunk changed.
- Silently using Last-Write-Wins on offline document edits, losing user data.

## Summary

Chunk files into SHA-256 addressed blocks, upload only delta hashes, commit new block lists in a metadata DB, and detect conflicts against `base_version`.

### Model answer

Cloud file storage splits files into small blocks addressed by their SHA-256 hashes and keeps file trees and block lists in a metadata database separate from immutable object storage. When a user edits part of a file, delta sync compares local and remote hash lists so only changed blocks are uploaded, while identical blocks across files are deduplicated automatically. If both a client and the server advance past the same base version, the system flags a conflict and preserves both versions as a conflicted copy instead of silently overwriting data.
