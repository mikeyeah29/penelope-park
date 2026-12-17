# Dinosaur Valley | Roku screensaver project plan

Build a standalone Roku TV screensaver that feels like watching a quiet wildlife documentary through a slowly moving window. The camera travels right past a pond, across a meadow and into woodland, eventually returning to the pond without a visible cut. Five distinct dinosaur designs live in this landscape. A viewer looking up a few minutes later should catch different behaviour.

## Start here, Codex

Read the repository instructions and inspect the existing project and all available references. Use this document as the task list. Implement the earliest unfinished milestone in the requested range. Tick tasks only when verified. Record the build command, evidence, unresolved issues and next task under Progress at the end. Keep hardware checks pending until someone actually runs the package on a Roku. Continue independent work when an asset or device is missing.

**First session goal** — deliver M1 through M3, including a viewable pond study, a sideloadable prototype and a concise report of any missing artwork or hardware checks. Review the result with Mike before producing the other four sets of animations. Preserve original files. Get approval before spending money, sending private artwork to external services or publishing.

## Inputs and defaults

- Put this file at the project root. Suggested locations are `references/pond-opening-to-meadow.webp` and `references/dinosaurs/` containing five images with any sensible filenames. Discover equivalent files elsewhere before asking for them.
- The supplied landscape is 2172 × 724. Start at its left edge, originally framed around both long necks and the herd. The proportional HD master is 2160 × 720 with a 1280 × 720 viewport and 880 pixels of travel. Extend the meadow for the full journey. Preserve proportions.
- Use the panorama for composition, light, colour and atmosphere. Use the five individual images for anatomy, markings, colour and distinctive silhouettes. Eight labelled candidates were supplied for five intended roles. See `art/cast.md`. A still provides a design reference. Walking, drinking and feeding require additional poses or an animated model.
- Start at 1280 × 720 on the device, aiming for a stable 30 frames per second. Keep high-resolution masters and evaluate 1080p on the target TV after profiling. These are design targets. Record the actual model, OS version, resolution and performance.
- Deliver an offline, silent experience. Keep text, controls, clocks, logos and debug information out of the finished scene.

## M1 · Establish the look and cast

- [x] Inspect all supplied references at full size (one landscape and eight animal PNGs). Make a contact sheet and a cast table with ID, filename, likely species or descriptive name, view angle, markings, scale, feeding style, proposed behaviour and missing views. Mark uncertain identifications.
- [x] Choose a small herbivore with a clear side or three-quarter view for the pilot. If the cast lacks a suitable animal, flag the mismatch and prototype the best supported action.
- [x] Create a clean pond background by reconstructing the areas hidden by the original animals, including shadows and reflections. Use available image editing tools. Keep a temporary reference crop for camera tests if clean artwork is pending.
- [x] Compose one high-quality 16:9 still with the pilot animal at its intended screen size. Match the pale sky, hazy blue ridges, dark tree line, sunlit grass, bright highlights on the water and shaded foreground ferns. Compare it alongside the matching crop of the reference.
- [x] Check the animal's feet, shadow, silhouette and waterline at TV size. Record what still looks pasted on and correct it before animating.

**Pass when** the cast is accounted for, the pilot looks grounded in the scene, and the bank is clean behind it. A temporary crop passes only the camera test.

## M2 · Prove the camera on Roku

- [x] Build a minimal standalone BrightScript package. Use `screensaver_title` in the manifest and `RunScreenSaver()` in source. Omit the channel title and Main entry point. Roku screensavers cannot play video. Use the native 2D drawing API with double-buffered roScreen, roBitmap and roRegion. 
- [ ] Confirm launch and rendering on hardware early.
- [x] Add a reproducible build command that validates asset paths and creates a ZIP with manifest and source at its root. Exclude references, Blender projects, previews and development tools. Include sideload and preview instructions.
- [x] Implement a 25-second left-to-right test pan across the original crop range. Use elapsed time, keep fractional positions internally and round consistently at draw time. For the pilot, restart the shot explicitly in test mode. M6 replaces this with the seamless route.
- [x] Add separate distant hills and foreground foliage where clean layers exist. Start with hills moving at 0.2×, the bank at 1× and foreground foliage at 1.3×. Extend layers beyond the frame. Keep the dinosaurs, shadows and pond attached to the same ground coordinates.
- [ ] Sideload and preview via Roku's screensaver settings. Check automatic idle launch and dismissal with a remote button. Log frame times in development builds. If physical access is unavailable, supply the ZIP and exact test steps and keep the device result pending.

**Pass when** the TV shows a smooth pan without gaps, judder, drifting scenery or a blank launch. A desktop preview can support visual review while this check is pending.

## M3 · Make one dinosaur convincing

- [x] Find or create a rigged model matching the pilot, or animate a sequence of carefully drawn poses based on the reference. Check reuse terms for external models. If only a still is available, identify the missing asset precisely and use a labelled temporary stand-in for integration.
- [x] Match camera angle, sunlight direction, softness and ground plane in Blender or the chosen animation tool. Animate a relaxed stance, weight shift, neck lowering, muzzle contact, a brief drink, head lift, swallow and return to idle. Keep the feet planted. Avoid stretching or rotating the entire cutout.
- [x] Render transparent frames at the intended display scale, initially sampling at 12–15 fps. Keep camera movement at the display target. Pack cropped frames into PNG sprite sheets with a stable foot anchor, per-frame offsets and durations. Store the muzzle contact frame and position.
- [x] Add a soft contact shadow, a narrow strip of grass in front of the toes and a small ripple starting exactly at muzzle contact. Clip ripples to water. Check that the head reaches the water throughout the pan.
- [x] Reuse the sequence for two or three individuals with different start times and pauses. Keep one looking up while another drinks. Avoid identical timing or evenly spaced animals.
- [x] Deliver a 25-second review clip or playable local preview made from the same assets and timing as the Roku build, plus the updated ZIP. Include a close view of the contact moment. The clip is for review only.

**Review decision** — watch from sofa distance. Does the animal feel heavy? Does its mouth meet the surface? Do the feet stay fixed while the camera passes? Does anything draw attention to the loop? Fix the weakest detail and repeat the test before scaling up.

## M4 · Build the continuous landscape

Use the following timings to storyboard a first three-minute circuit. Adjust for composition and available species. Keep the camera moving at an even speed through every join.

| Time | View | What the viewer might notice |
| --- | --- | --- |
| 0–35 s | Pond and far bank | One animal pauses mid-drink as another takes a sip. |
| 35–75 s | Open meadow | A small group crosses behind shrubs, with a slower animal trailing. |
| 75–115 s | Tall trees | A browser reaches for leaves. The branch moves as it takes a mouthful. |
| 115–150 s | Woodland clearing | A different silhouette appears between trunks, then disappears behind foliage. |
| 150–180 s | Ferns and returning shoreline | The pond reappears through greenery and the opening view returns. |

- [ ] Extend the panorama in overlapping sections using shared landmarks, a consistent horizon, lighting and colour grade. Inspect both edges of every join at full size. Preserve stretches of open grass.
- [ ] Separate only layers that benefit from depth. Restore hidden areas behind moving foliage. Paint foreground masks for grass, banks and tree trunks. Define walk paths, water contact points and reachable branches in world coordinates.
- [ ] Divide artwork into device-sized tiles. Load visible tiles and upcoming neighbours, release distant tiles and test a complete pass. Keep each roBitmap within 2048 × 2048. Estimate decoded bytes as width × height × 4 per bitmap and measure actual behaviour.
- [ ] Set each layer's repeat distance so the camera travels a whole number of that layer's repeats per circuit, or wrap layers independently with seamless edges. Test the final-to-first transition at normal and accelerated speed.

**Pass when** the entire route works without animals, visible seams, jumping layers or uncovered edges.

## M5 · Complete all five dinosaurs

- [ ] Assign each reference a role based on its anatomy and the approved cast table. Reuse the pilot as one of the five. Include pond drinking, walking and tree browsing where anatomically appropriate. Give every design a recognisable idle pose and at least one characteristic action.
- [ ] Produce and review the remaining four individually. Match each to its reference in a side-by-side still, then inspect the motion at normal speed. Keep the same light direction across species.
- [ ] For walkers, measure stride length and match movement across the ground to planted foot positions. For browsers, line up the mouth with a reachable branch and trigger leaf movement at contact. For large animals, let the weight shift before the next step.
- [ ] Store animation names, frame durations, anchors, contact events and legal transitions in data. Share sheets between instances. Give each individual its own state and varied pause durations. Use a fixed random seed for repeatable tests.
- [ ] Check animals against foreground masks, especially feet, tails and necks. Keep walkers on dry ground, avoid intersecting bodies and preserve consistent scale with distance.

**Pass when** all five designs are recognisable in motion, all three requested behaviours appear and a second circuit has different timing.

## M6 · Finish the illusion and the loop

- [ ] Add restrained, local animation to water glints, ripples, fern tips and feeding branches. Keep most of the scene still. Compare with effects switched off.
- [ ] Wrap the camera without resetting animal states. Draw objects near the seam in the correct wrapped position and avoid duplicate spawns. Preload the opening tiles before the final turn.
- [ ] Capture the last ten seconds followed by the first ten seconds. Check frame by frame for position jumps, changing exposure, missing sprites and shadow flicker. Watch two full loops at normal speed.
- [ ] Review on the TV from typical viewing distance. Tune the speed so the viewer has time to see a complete drink or bite. Simplify any distracting movement.

**Pass when** the join is hard to spot and the scene stays calm through repeated viewing.

## M7 · Profile, test and deliver

- [ ] Measure the busiest herd, largest sprite, tile transitions and loop boundary. Record median and 95th percentile frame times, longest stall, working bitmap estimate and package size. Aim for a 33 ms frame budget at 30 fps. Investigate spikes and avoid file decoding in the draw loop.
- [ ] If performance falls short, trim transparent margins, reuse sheets, reduce offscreen work and simplify distant effects first. Retest the same camera path after each change. Compare 720p and 1080p only on supported hardware.
- [ ] Run a one-hour soak test on the target Roku. Check for crashes, progressive slowdown, missing textures, visible resets and memory growth. Repeat idle launch, dismissal and relaunch. Verify offline operation.
- [ ] Rebuild from a clean checkout. Confirm all five animals and all actions are present, temporary art is gone and development overlays are disabled. Keep originals and editable animation sources outside the install ZIP.
- [ ] Deliver the versioned ZIP, source, asset export commands, concise README, test results, known limitations and a short recording of the finished route. List third-party asset sources and permissions. Treat public store submission as a separate decision.

**Done when** Mike can install the package, select it as a screensaver, leave the television idle and watch the complete looping world with all five dinosaurs. Record any untested devices explicitly.

## Technical references

Check these official pages against the target device before implementation.

- [Roku screensaver entry point, manifest and restrictions](https://developer.roku.com/dev/docs/screensavers)
- [Roku developer mode and sideloading](https://developer.roku.com/dev/docs/developer-setup)
- [roScreen](https://developer.roku.com/dev/docs/roscreen) · [roBitmap](https://developer.roku.com/dev/docs/robitmap) · [roRegion](https://developer.roku.com/dev/docs/roregion)
- [Blender image sequence rendering](https://docs.blender.org/manual/en/latest/render/output/animation.html)

## Progress

### 17 December 2026 · Intake

Read the entire original in `references/PLAN.md` and inspected all nine PNGs at source size. This root copy tracks work. The supplied panorama is 2172 × 724 and has exactly the planned 3:1 aspect. At 720p the world is 2160 px wide with 880 px of travel. Eight labelled designs are present. Keep all eight inventoried and leave the final selection of five open. Use 06 Dryosaurus for this test. The only source pose is mid-stride on an opaque patterned backdrop. A grounded two-foot stance and the entire drinking action need new geometry.

Local tools include Blender 5.4 alpha, Python 3.12 with Pillow and NumPy, FFmpeg and Chrome. No existing rig, code, device details or configured Roku target found. Use local reconstruction for private artwork and text-only built-in generation for new foliage. Checked the linked Roku documentation for standalone discovery, developer installation, screen buffering, alpha, bitmap limits and regions. Device checks remain open.

### M1 · Plate and cast

See `review/cast.jpg`, `art/cast.md`, `art/pond-clean.png` and `review/reference.png`. Rebuilt the bank with local meadow, forest, soil and water samples. Removed a residual head and a neck fragment spotted on the first inspection. Some cloned foliage and softer transitions remain. Run `python3 tools/landscape.py` with Pillow and NumPy. The new foreground source and text-only ImageGen brief are in `art/bracken.png` and `art/prompt.txt`.

### M1 · Look review

Created five pose tests in Blender and inspected `review/study.png` at native 1280 × 720 alongside the original crop in `review/comparison.jpg`. The left image in the pair is the reference. The first render lost the arms in shadow and visibly floated. Added sky fill, warm reflected light, corrected elbows, toe masking and layered shadows. Muzzle and bank overlap by about two pixels. Shortened the grass after seeing a straight fringe. Replaced a stretched ridge fill with a fade in the distant haze. TV-size checks here mean HD pixel inspection on desktop. Sofa-distance review is still needed.

### M2 · Native prototype

Added standalone `RunScreenSaver()`, HD double buffering, preloaded bitmaps, region drawing, elapsed-time 25 s test reset and 0.2 / 1 / 1.3 motion. An empty-cast camera build passed BrighterScript 0.73.10 and `python3 tools/build.py` ZIP validation. No connecting to a TV or replacing a sideload without a specified device. Launch, idle activation, dismissal, timing and visual quality on the device remain pending.

### M3 · 17 December 2026 · Desktop review ready

- Built the pilot locally in Blender. A Python pose solver controls the hips, paired knee arcs, planted toes, spine, counterbalancing tail, neck, mandible and throat. The result is baked as 180 editable shape keys in `art/dryosaurus.blend`. It has a 9° elevated orthographic camera, warm edge light, sky and ground fill, a mottled olive hide and pale countershading. No borrowed mesh. This is a custom one-action model with inferred proportions, without a reusable armature for walking.
- Rendered 600 × 360 RGBA using Cycles and sampled at 15 Hz. The 120-pose drink and 60-pose idle share one 2048 × 1462 cropped atlas. Crops align to the foot anchor on an eight-pixel grid so 7/8, 1 and 9/8 scales stay planted. Three unevenly spaced individuals use different starts and pauses. Each tick lasts 1/15 s. Timing, offsets and contacts are in `roku/shot.json`.
- The first visible touch preceded the initial Blender sip-depth marker. Switched to rendered alpha against the local water mask. Wet poses are 47–77 at (537, 512), 47–77 at (813, 530), and 46–78 at (1023, 537), in world pixels. Added clipped wavelets and a low-contrast broken snout reflection. Reduced the overly bright toe fringe after enlarging the first composite.
- Inspected the opening, final frame, intermediate pan samples, poses and the enlarged contact view. FFmpeg decoded 750 frames of silent 1280 × 720 at 30 Hz in `review/pond.mp4` and 240 frames in `review/drink.mp4`. `review/contact.png` captures first touch on the largest animal. The review clip uses the shipped PNGs and native shot data. It is excluded from the ZIP.
- Built with `python3 tools/build.py` and `python3 tools/build.py --debug`. BrighterScript 0.73.10 parsed and validated the source. `python3 tools/verify.py` with Pillow and NumPy checked identical ZIP rebuilds, the world endpoints, all 750 viewport positions, reset, both sampled toe tips (zero measured pixel spread across all 180 poses at each size), muzzle intervals and ripple clipping. Release ZIP is 5,173,647 bytes. Estimated decoded PNGs total 19,970,424 bytes plus 7,372,800 bytes for two screen buffers, before runtime overhead. No device memory measurement yet.
- See [README](README.md) for sideloading, development logging and reproducible art export. Blender reported sandbox warnings for its external thumbnail and extension caches. The saved project reopened with all 180 shape keys and markers, and the PNG sequence completed.

### Review gate

Stop here. Assess the weight of the crouch and recovery, repeated silhouette, softened cloned patches on the bank, fixed shadow shapes and visible 25-second test reset. Device model, OS, output mode, real cadence, startup, remote dismissal and idle relaunch are unverified. Next step is Mike's visual review and a physical Roku pass. No world extension or other species animation has started.
