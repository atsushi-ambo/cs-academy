# Design a video streaming service (HLS and CDN)

## Why this matters

Video accounts for the majority of global internet traffic. Designing a YouTube- or Netflix-like pipeline brings together direct-to-object-storage uploads, parallel DAG transcoding, HLS chunking, Adaptive Bitrate (ABR), and CDN caching.

## Pipeline overview

```text
Upload: Creator --pre-signed URL--> Raw Object Store --> Transcoding DAG (GOP split + multi-bitrate) --> Encoded Store
Stream: Viewer  --> CDN Edge (cached .m3u8 & .ts chunks) --miss--> Origin Shield --> Encoded Store
```

## Key design decisions

- **Pre-signed URLs**: Stream raw uploads straight to S3/GCS so API servers never proxy gigabytes of video.
- **Parallel GOP transcoding**: Split videos at keyframes and encode chunks across many workers in parallel.
- **HLS + ABR**: Short 4–6s segments let players seamlessly switch between 360p, 720p, and 1080p mid-playback.
- **CDN caching**: Immutable `.ts`/`.m4s` segments cache cleanly at edge PoPs, drastically cutting origin load and viewer latency.

## Common mistakes

- Serving one monolithic MP4 file without ABR, causing mobile viewers to buffer constantly.
- Forgetting to divide kilobits by 8 when estimating megabytes/gigabytes of CDN egress.
- Transcoding every video to 4K/AV1 eagerly even if it gets zero views.

## Summary

Split uploads into parallel-transcoded HLS segments, let clients run ABR with a safety margin, and serve immutable chunks from CDN edges.

### Model answer

Video platforms transcode uploads into short 4 to 6 second HLS segments across multiple bitrates so workers can encode chunks in parallel and players can adapt quickly to changing networks. Before downloading each segment, the player's Adaptive Bitrate algorithm picks the highest rendition that fits inside its measured bandwidth with a safety margin, preventing rebuffering stalls. Because each segment is an immutable HTTP object, CDN edge servers cache popular chunks near viewers and offload over 95% of egress traffic from origin storage.
