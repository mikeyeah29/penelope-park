# Dinosaur Valley • Performance 0.7

[0.7 release](dist/Dinosaur-Valley-0.7.zip) · [0.7 diagnostic build](dist/Dinosaur-Valley-0.7-debug.zip) · [Desktop test report](review/7a/README.md) · [Run on a Roku](#run-on-a-roku)

The current art studies are [Parasaurolophus in the meadow](#parasaurolophus-study-8a) and [Iguanodon in the clearing](#iguanodon-study-8a). The six-minute recording in `review/valley.mp4` uses Git LFS. If a checkout contains only its pointer, run `git lfs pull` with Git LFS installed.

The 0.7 player loads scenery and dinosaur sheets ahead of the camera. Estimated peak bitmap and screen buffer memory fell by 26%, from 71.2 to 52.4 MB. All 16,200 desktop frames matched 0.6 pixel for pixel, so the recordings below still show the route and timing. Roku playback and memory use remain unverified.

## Build and check 7A

Run from the repository root with Python 3.10 or later, Pillow and NumPy. The builder reads the supplied 0.6 release ZIP. If it is missing, rebuild it with `python3 tools/build.py --atmosphere` first.

```sh
python3 tools/build_7a.py
python3 tools/build_7a.py --debug
python3 tools/verify_7a.py
python3 tools/profile_7a.py --laps 3
```

The profiler writes `.work/m7/profile.json` and fails if any RGB frame differs. The [recorded run](review/7a/profile.json) includes the package hashes. The [native player](performance/source/) uses [asynchronous texture requests](https://developer.roku.com/dev/docs/iftexturerequest) and [texture cache management](https://developer.roku.com/dev/docs/iftexturemanager). If a texture is late, the player keeps the last complete frame on screen.

## Parasaurolophus study 8A

[Reference and profiles](review/8a/parasaurolophus.png) · [Motion comparison](review/8a/parasaurolophus-comparison.mp4) · [Full meadow](review/8a/meadow.mp4) · [Editable Blender model](art/animals/parasaurolophus-8a.blend)

The redesigned crest sweeps forward over the bridge of the bill. The eyelids follow the existing blink and the cheek uses a finer pattern than the neck. The comparison follows the nearer animal for 12 seconds. The [wide view](review/8a/meadow.png) shows the same model at full scale and seven-eighths scale. Neither 8A study changes the 0.7 release.

The following commands read the original model and replace the separate Parasaurolophus 8A study outputs. Save hand edits to the study separately first. Both studies use the same Blender exporter, Python dependencies and video tools.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/parasaurolophus_8a.py -- bake
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
"$PY" tools/review_8a.py --parasaurolophus
```

Use `-- study` in place of `-- bake` for the quick portrait in `.work/m8p/draft.png`. The review renderer reads the baked poses. It rebuilds both sprite regions crossed by the crest and checks the same 360 landscape frames at both animal scales.

## Iguanodon study 8A

[Reference and profiles](review/8a/iguanodon.png) · [Motion comparison](review/8a/comparison.mp4) · [Full clearing](review/8a/clearing.mp4) · [Editable Blender model](art/animals/iguanodon-8a.blend)

Both 12-second clips use the same stretch of the second lap. The comparison follows the head through a blink and a walk. The full view shows how much detail survives at 1280 × 720. The desktop preview replaces only the front portion of the Iguanodon sprite. It uses the 0.6 scene and timing verified against 0.7. The 0.7 packages still contain the original head.

To regenerate the study on this Mac, save any hand edits to the 8A scene separately first. The bake reads the original model and writes the separate 8A scene, two portraits and 60 poses. The review script needs Pillow, NumPy, FFmpeg with libx264 and the macOS Arial and Georgia fonts.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/iguanodon_8a.py -- bake
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
"$PY" tools/review_8a.py
```

Use `-- study` in place of `-- bake` for a quick Blender portrait in `.work/m8/draft.png`. It leaves the saved scenes and review files alone.

## Atmosphere 0.6

[Effects comparison](review/motion-comparison.mp4) · [Pond crossing](review/valley-loop.mp4) · [Two full circuits](review/valley.mp4)

Start with the 28-second comparison. The top view holds the ferns still and disables water and branch effects. The bottom view shows the same animal poses and camera timing with motion enabled. The four close views cover pond reflections, a drink, a bite and the fern tips. The labels appear only in this comparison.

The 20-second crossing moves into the second lap at 10 seconds. The six-minute recording plays two continuous laps at 30 fps. On the first lap, watch the middle Dryosaurus start drinking at about 1 second and the Apatosaurus begin its reach at about 70 seconds. Animal timing changes on the return.

The [0.6 release](dist/Dinosaur-Valley-0.6.zip) and [diagnostic build](dist/Dinosaur-Valley-0.6-debug.zip) remain available for comparisons. The renderer is silent, offline and uses local PNGs.

## Build and check M6

The supplied assets need only Python 3 to package. Run from the project root. For the previews and checks, use Python with NumPy and Pillow, FFmpeg with libx264 and macOS Arial Bold for the comparison labels.

```sh
python3 tools/build.py --atmosphere
python3 tools/build.py --atmosphere --debug
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
"$PY" tools/verify_atmosphere.py --video
```

To regenerate the two PNG sheets and cue data, run `"$PY" tools/atmosphere.py` before building. To recreate the videos, run `"$PY" tools/atmosphere_preview.py` after building. Use `--details` to render only the comparison and crossing. Omit `--video` from verification to check just the packages and desktop renderer.

The [effects generator](tools/atmosphere.py) uses the existing shoreline masks and procedural waves and leaf geometry. The [native player](atmosphere/source/effects.brs) follows the ground for the water and the faster foreground for the ferns. It releases the water sprites inland and loads them before the shore returns. The builder places the feeding branch behind the jaw in 0.6. No new external art is required.

For static validation of the assembled source, use the BrighterScript installation described below.

```sh
unzip -oq dist/Dinosaur-Valley-0.6.zip -d .work/m6/app
.work/node_modules/.bin/bsc --rootDir .work/m6/app --createPackage false --copyToStaging false
```

---

## Previous milestone • Wildlife 0.5

[Three-minute wildlife circuit](review/wildlife.mp4) · [Four close views](review/companions.mp4) · [Reference comparisons](review/companions.jpg) · [Pond crossing](review/wildlife-loop.mp4) · [Six frames](review/wildlife.jpg)

Eight individuals share five designs. The three Dryosaurus drink in the opening view. Two Parasaurolophus walk through the meadow at different times. Watch for Ankylosaurus grazing near the edge of the trees, Apatosaurus feeding at the canopy and Iguanodon crossing behind the trunks. The 28-second detail reel shows the four new animals in cast order for seven seconds each, enlarged from the same 720p frames. Only the camera loops every three minutes. Pauses and starts vary across passes.

The [release ZIP](dist/Dinosaur-Valley-0.5.zip) and [diagnostic ZIP](dist/Dinosaur-Valley-0.5-debug.zip) are unsigned development builds. Use the [sideload instructions](#run-on-a-roku) below with 0.5 at the final hardware test. Both use the approved 0.4 landscape and 0.3 pond sprites. Desktop results cannot establish Roku launch, decode stalls, available memory or frame pacing.

## Build and check M5

From the project root, package the exported PNGs and timelines with Python 3. The builder inserts the cast layer between the bank and foreground in a copy of the 0.4 BrightScript source. The older builds remain independent.

```sh
python3 tools/build.py --wildlife
python3 tools/build.py --wildlife --debug
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
"$PY" tools/verify_herd.py
"$PY" tools/herd_preview.py
```

The checks and review renderer need Pillow and NumPy. Videos also need FFmpeg with libx264. Use `--stills` with the preview script to skip encoding. To validate the assembled native source with the local BrighterScript installation, run the following.

```sh
unzip -oq dist/Dinosaur-Valley-0.5.zip -d .work/m5/test-package
.work/node_modules/.bin/bsc --rootDir .work/m5/test-package --createPackage false --copyToStaging false
```

To regenerate the four companions, save any manual Blender edits separately first. These commands replace their working scenes, intermediate renders and derived assets. The original references and earlier releases stay in place.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/herd.py -- all
"$PY" tools/herd_pack.py
python3 tools/build.py --wildlife
python3 tools/build.py --wildlife --debug
"$PY" tools/verify_herd.py --exports
"$PY" tools/herd_preview.py
```

The [Blender scenes](art/animals/) contain absolute shape keys for the idle and action sequences. [Pose controls](tools/herd.py) reconstruct the hidden sides, feet and motion locally from one supplied pose per design. No third-party animal meshes or animation libraries were used. These are artistic approximations. In particular, the armour repeats, the feet have simplified toes and the contact shadows approximate the light. The giant's tail and feet stay still during its reach.

The [packer](tools/herd_pack.py) exports cropped sprite regions, foot-relative offsets, contacts, legal transitions and seeded schedules in [cast.json](wildlife/cast.json). A schedule entry contains the exclusive end tick, clip index and starting travel in pixels. A tick lasts 1/15 second. The renderer distributes the clip's frames across that interval. Walkers take whole strides and return to their starting marks only when offscreen. Stationary animals run on individual clocks. [Native drawing](wildlife/source/animals.brs) loads each group's art 150 ground pixels before its zone enters view and releases the regions after the zone passes. The desktop preview caches sprites for encoding.

---

## Previous milestone • Landscape 0.4

[Watch the three-minute circuit](review/circuit.mp4) · [Review at 10×](review/circuit-fast.mp4) · [Check the loop](review/shoreline-loop.mp4) · [View six frames](review/landscape.jpg)

M4 is a silent, animal-free camera test. Follow the pond into grassland, past the tall conifers, through a shaded clearing and back to the same shore. The quick review includes two seconds on either side of the circuit. The normal-speed loop detail crosses the origin at 10 seconds. The previous 0.3 study with the animated Dryosaurus remains below.

Use the [0.4 Roku ZIP](dist/Dinosaur-Valley-0.4.zip) or [0.4 timing build](dist/Dinosaur-Valley-0.4-debug.zip) for the eventual hardware test. Follow the sideload steps below, substituting the 0.4 package. In this version there should be no visible restart. The device renders local PNG layers using [BrightScript](route/source/valley.brs). The videos and working files are excluded. Device testing is deferred to the end of the project.

## Build and check M4

Run from the project root. ZIP creation needs only Python 3. The local tests and art exporter use NumPy and Pillow. Review encoding also uses FFmpeg with libx264.

```sh
python3 tools/build.py --route
python3 tools/build.py --route --debug
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
"$PY" tools/verify_route.py
"$PY" tools/route_preview.py
```

To regenerate the route assets before those commands, run `"$PY" tools/route_art.py` followed by `"$PY" tools/route_layers.py`. The first stage uses the existing pond exports and writes intermediate tree mattes in `.work/route`. The second exports the [route data](route/route.json), plant images and [animal staging guides](art/route/staging.json). The [five new masters](art/route/) came from built-in ImageGen using [text-only prompts](art/route/prompts.txt). No private reference files were uploaded. Optional static check with the validator installed below runs with `.work/node_modules/.bin/bsc --rootDir route --createPackage false --copyToStaging false`.

The foreground, bank and distant hills wrap independently. The native renderer holds the current ground tile plus three ahead, loading one replacement every 20 seconds. Console timing is available in the diagnostic build. A synchronous PNG decode could cause a hitch on slower TVs. See [the progress log](PLAN.md) for desktop measurements and open device checks.

---

## Previous milestone • Pond study 0.3

Open [the 25-second pan](review/pond.mp4) locally in QuickTime. Watch the [eight-second tracking detail](review/drink.mp4) to judge foot placement and weight transfer. The tracking view enlarges the same HD pixels three times. It adds no detail. The main pan starts mid-drink, reaches a second drink around 4.1 s and a third around 9.1 s. The shot deliberately resets at 25 seconds on Roku.

[First contact](review/contact.png) · [Reference on left and study on right](review/comparison.jpg) · [Cast sheet](review/cast.jpg) · [Design notes](art/cast.md) · [Working plan](PLAN.md)

## Run on a Roku

For the earlier 0.3 study, the [release ZIP](dist/Dinosaur-Valley-0.3.zip) is an unsigned development sideload. The [diagnostic ZIP](dist/Dinosaur-Valley-0.3-debug.zip) adds console timings. Both render locally with BrightScript, without audio, video playback or interactive controls. Hardware validation is pending.

1. Record the model and Roku OS from **Settings → System → About**, plus the display mode. The renderer requests 1280 × 720. Use a test device on the same network. Sideloading replaces the existing development app.
2. Follow [Roku's developer setup](https://developer.roku.com/dev/docs/developer-setup). With an enrolled developer account, press Home three times, Up twice, then Right, Left, Right, Left, Right. Note the displayed device URL, enable the installer, review the licence, set a password and allow the reboot.
3. Open that URL on the computer and sign in as `rokudev` with the password. In **Development Application Installer**, upload one of the ZIPs intact, select ZIP compression and install. Check the installer for compile errors.
4. Use **Settings → Theme → Screensavers → Dinosaur Valley**. Choose Preview and then set it as the active screensaver. Look for a clean first frame, continuously covered edges, no seam between bank tiles, steady movement and the expected loop behaviour. The 0.3 pilot restarts after 25 seconds. The 0.4 circuit should run continuously. A standalone screensaver is listed in settings. See [Roku screensavers](https://developer.roku.com/dev/docs/screensavers).
5. Set a short screensaver wait time under Theme. Leave the Home screen untouched for that interval, verify automatic launch, press a direction key once to dismiss and check the previous screen returns. Repeat after disconnecting the network to check offline operation. Restore the original wait time afterwards.
6. For timing, install the diagnostic build and connect with `nc ROKU_IP 8087` on the local network. Preview for at least two passes. Every 150 presented frames, 0.7 reports the median, 95th percentile, longest interval and number of holds. Record these alongside the model, OS, output resolution, texture errors and any visible stutter. Earlier builds report the mean and longest interval. The 30 Hz target is 33.3 ms. Console statistics include presentation and waiting. No telemetry leaves the device.

## Reproduce

From the project root, the supplied assets need only Python 3 for packaging.

```sh
python3 tools/build.py
python3 tools/build.py --debug
```

The builder checks required assets, image and atlas bounds, timelines, entry point and manifest. It includes only the manifest, BrightScript, shot data and named PNGs. The debug switch changes the packaged JSON only.

To reproduce the preview or tests, use a Python environment with Pillow and NumPy, plus FFmpeg with libx264 for video. The local build used Python 3.12, Pillow 13 and NumPy 2.3.5. On this Mac the bundled interpreter is available as follows.

```sh
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
"$PY" tools/preview.py
"$PY" tools/verify.py
```

To regenerate the art from source, run the following **before** rebuilding the ZIPs, preview and tests. This replaces derived assets including the Blender file. Save hand edits separately. The contact sheet uses the macOS Arial font. Blender was tested with 5.4 alpha and CPU Cycles. The source program defines the pose controls and bakes them to editable absolute mesh shape keys in [the Blender scene](art/dryosaurus.blend). The frame sequence is disposable.

```sh
"$PY" tools/landscape.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/dryosaurus.py -- --all
"$PY" tools/pack.py
```

Optional BrightScript validation uses BrighterScript 0.73.10.

```sh
npm install --prefix .work --no-audit --no-fund brighterscript@0.73.10
.work/node_modules/.bin/bsc --rootDir roku --createPackage false --copyToStaging false
```

## What to judge

All three animals reuse one 15 Hz sequence with independent timing and scale. The 30 Hz camera and the review compositor read the same [shot data](roku/shot.json). A zero-based frame lasts one 15 Hz tick. Atlas offsets are relative to the fixed foot anchor. Each ripple starts on the first sample where the rendered muzzle overlaps water, with a separate clip mask per location. The desktop renderer uses bilinear filtering for scaled sprites. Device filtering, launch time, memory pressure and frame pacing can differ.

The left forest and shoreline use cloned local samples. Some transitions are soft. Ground shadows are fixed soft masks. The body and tail proportions and hidden limbs are inferred from one running view, with small muscle and skin detail limited by the pilot scale. Check the crouch and swallow from sofa distance before approving additional work.

The panorama and eight animal references are supplied artwork. Originals remain unchanged. The foreground [bracken](art/bracken.png) uses built-in ImageGen with a [text-only prompt](art/prompt.txt). The animated mesh was created locally without an external model. No publication or wider asset licence is assumed.
