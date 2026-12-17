# Dinosaur Valley • Pond study 0.3

Open [the 25-second pan](review/pond.mp4) locally in QuickTime. Watch the [eight-second tracking detail](review/drink.mp4) to judge foot placement and weight transfer. The tracking view enlarges the same HD pixels three times. It adds no detail. The main pan starts mid-drink, reaches a second drink around 4.1 s and a third around 9.1 s. The shot deliberately resets at 25 seconds on Roku.

[First contact](review/contact.png) · [Reference on left and study on right](review/comparison.jpg) · [Cast sheet](review/cast.jpg) · [Design notes](art/cast.md) · [Working plan](PLAN.md)

## Run on a Roku

The [release ZIP](dist/Dinosaur-Valley-0.3.zip) is an unsigned development sideload. The [diagnostic ZIP](dist/Dinosaur-Valley-0.3-debug.zip) adds console timings. Both render locally with BrightScript, without audio, video playback or interactive controls. Hardware validation is pending.

1. Record the model and Roku OS from **Settings → System → About**, plus the display mode. The renderer requests 1280 × 720. Use a test device on the same network. Sideloading replaces the existing development app.
2. Follow [Roku's developer setup](https://developer.roku.com/dev/docs/developer-setup). With an enrolled developer account, press Home three times, Up twice, then Right, Left, Right, Left, Right. Note the displayed device URL, enable the installer, review the licence, set a password and allow the reboot.
3. Open that URL on the computer and sign in as `rokudev` with the password. In **Development Application Installer**, upload one of the ZIPs intact, select ZIP compression and install. Check the installer for compile errors.
4. Use **Settings → Theme → Screensavers → Dinosaur Valley**. Choose Preview and then set it as the active screensaver. Look for a clean first frame, continuously covered edges, no seam between bank tiles, steady movement and a single expected restart. A standalone screensaver is listed in settings. See [Roku screensavers](https://developer.roku.com/dev/docs/screensavers).
5. Set a short screensaver wait time under Theme. Leave the Home screen untouched for that interval, verify automatic launch, press a direction key once to dismiss and check the previous screen returns. Repeat after disconnecting the network to check offline operation. Restore the original wait time afterwards.
6. For timing, install the diagnostic build and connect with `nc ROKU_IP 8087` on the local network. Preview for at least two passes. Record the 150-frame mean and longest interval alongside the model, OS, output resolution and any stutter. The 30 Hz target is 33.3 ms. Console statistics include presentation and waiting. No telemetry leaves the device.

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
