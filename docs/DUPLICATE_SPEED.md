# Duplicate search speed

Русская версия: [DUPLICATE_SPEED_RU.md](DUPLICATE_SPEED_RU.md).

- "Только полные копии (быстро)" groups files by size, skips the ones with a unique size and hashes the rest; it decodes no images and no video frames.
- The other levels compute visual signatures. Video and animated GIFs need frames, so FFmpeg usually makes them faster and more reliable.
- The scan has a "Потоки" (workers) setting. More workers help on SSDs and many cores; very large videos stay disk-bound.
- The model check of unclear pairs is slow by design.

For large video libraries start with exact copies, then run a deeper level only on folders where near-duplicates matter.
