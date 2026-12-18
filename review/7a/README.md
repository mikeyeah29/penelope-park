# Dinosaur Valley 7A · Desktop performance

The 0.7 desktop replay matched all 16,200 RGB frames of 0.6 across three 180-second laps. The estimated peak for live bitmaps and two screen buffers fell by 18.7 MB (26.3%). The release ZIP grew by 241,695 bytes (1.0%).

| Measurement | 0.6 | 0.7 |
| --- | ---: | ---: |
| Release ZIP, bytes | 23,808,372 | 24,050,067 |
| Peak live PNGs, decoded bytes | 63,795,512 | 45,073,208 |
| Peak including two HD buffers, bytes | 71,168,312 | 52,446,008 |
| Initial load, ms | 180.648 | 134.175 |
| Median draw, ms | 2.205 | 2.186 |
| 95th percentile draw, ms | 3.149 | 2.969 |
| Longest draw, ms | 61.510 | 41.569 |
| Draws over 33.33 ms | 16 | 1 |

## Where time went

In 0.6, 15 of the 16 over-budget draws included synchronous image loads. In 0.7, the player keeps three ground tiles instead of four, splits large sheets around transparent areas and requests images before they enter the view. The desktop worker finished every requested texture before first use during playback.

| Scene or event | 0.6 p95, ms | 0.7 p95, ms | 0.7 longest, ms |
| --- | ---: | ---: | ---: |
| Load or request started | 55.563 | 4.095 | 4.845 |
| Pond | 3.128 | 3.541 | 4.594 |
| Busiest herd (five actors) | 3.480 | 3.164 | 4.261 |
| Apatosaurus | 2.735 | 2.314 | 4.370 |
| Within 3 px of a tile edge | 15.699 | 3.303 | 3.628 |
| Within 72 px of the loop join | 2.819 | 2.964 | 4.057 |

Scene ranges overlap. The two versions start loads at different times. The pond and join had slightly higher 95th percentiles in this run, with no over-budget 0.7 draws in either range.

The one slow 0.7 draw occurred at frame 9,584, sixteen frames before the next ground request. No texture wait was recorded. Eight replays of the same 121-frame window after warming the starting textures took 2.065–3.044 ms at that frame. The longest of the 968 draws was 5.190 ms. The original spike remains unexplained and is included in the totals. See the [focused replay measurements](recheck.json).

## How to interpret the results

The [desktop profiler](../../tools/profile_7a.py) reads the two release ZIPs on Apple silicon using Python 3.12.14 and Pillow 13.0.0. It times unpaced 1280 × 720 composition, including any draw-thread loading or waiting. It uses one background decode worker for 0.7. Frame hashing, presentation and playback sleeps are excluded. The 33.33 ms threshold represents 30 fps. These timings vary with host load.

The estimate reserves four bytes per pixel for each requested image, including pending requests, plus 7,372,800 bytes for two screen buffers. It excludes decoder scratch space, retained cache entries, graphics driver allocations and runtime overhead. Actual Roku memory use and frame pacing remain unknown.

The [verification script](../../tools/verify_7a.py) checked 900 pose and scale combinations, all 6,480 ground positions, repeated wraps, skipped intervals and 206 frames against the original 0.6 compositor. BrighterScript validated the assembled 0.7 release source. Both 0.7 ZIPs reproduced byte-for-byte in a separate build directory.

See the [build commands](../../README.md#build-and-check-7a) and [full run including hashes and load events](profile.json). On a Roku, use the [diagnostic build](../../dist/Dinosaur-Valley-0.7-debug.zip) to check initial load, texture readiness, frame intervals and holds. Check memory stability, idle launch, dismissal, offline playback and the one-hour soak on hardware before signing off.
