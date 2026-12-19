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
- [ ] Confirm launch and rendering on hardware during the final device pass.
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

- [x] Extend the panorama in overlapping sections using shared landmarks, a consistent horizon, lighting and colour grade. Inspect both edges of every join at full size. Preserve stretches of open grass.
- [x] Separate only layers that benefit from depth. Restore hidden areas behind moving foliage. Paint foreground masks for grass, banks and tree trunks. Define walk paths, water contact points and reachable branches in world coordinates.
- [x] Divide artwork into device-sized tiles. Load visible tiles and upcoming neighbours, release distant tiles and test a complete pass. Keep each roBitmap within 2048 × 2048. Estimate decoded bytes as width × height × 4 per bitmap and measure desktop behaviour.
- [ ] Confirm device memory and decode stalls on the physical Roku in the final hardware pass.
- [x] Set each layer's repeat distance so the camera travels a whole number of that layer's repeats per circuit, or wrap layers independently with seamless edges. Test the final-to-first transition at normal and accelerated speed.

**Pass when** the entire route works without animals, visible seams, jumping layers or uncovered edges.

## M5 · Complete all five dinosaurs

- [x] Assign each reference a role based on its anatomy and the approved cast table. Reuse the pilot as one of the five. Include pond drinking, walking and tree browsing where anatomically appropriate. Give every design a recognisable idle pose and at least one characteristic action.
- [x] Produce and review the remaining four individually. Match each to its reference in a side-by-side still, then inspect the motion at normal speed. Keep the same light direction across species.
- [x] For walkers, measure stride length and match movement across the ground to planted foot positions. For browsers, line up the mouth with a reachable branch and trigger leaf movement at contact. For large animals, let the weight shift before the next step.
- [x] Store animation names, frame durations, anchors, contact events and legal transitions in data. Share sheets between instances. Give each individual its own state and varied pause durations. Use a fixed random seed for repeatable tests.
- [x] Check animals against foreground masks, especially feet, tails and necks. Keep walkers on dry ground, avoid intersecting bodies and preserve consistent scale with distance.

**Pass when** all five designs are recognisable in motion, all three requested behaviours appear and a second circuit has different timing.

## M6 · Finish the illusion and the loop

- [x] Add restrained, local animation to water glints, ripples, fern tips and feeding branches. Keep most of the scene still. Compare with effects switched off.
- [x] Wrap the camera without resetting animal states. Draw objects near the seam in the correct wrapped position and avoid duplicate spawns. Preload the opening tiles before the final turn.
- [x] Capture the last ten seconds followed by the first ten seconds. Check frame by frame for position jumps, changing exposure, missing sprites and shadow flicker. Watch two full loops at normal speed.
- [ ] Review on the TV from typical viewing distance. Tune the speed so the viewer has time to see a complete drink or bite. Simplify any distracting movement.

**Pass when** the join is hard to spot and the scene stays calm through repeated viewing.

## M7A · Establish a performance baseline

- [x] Profile 0.6 and 0.7 on desktop over the same three laps. Include the pond, busiest herd, largest browser, tile transitions and loop boundary. Record package size, estimated working memory, median, 95th percentile and worst draw time.
- [x] Reduce transparent sprite area and ground tile residency. Request local textures ahead of use, release them after use and report missed deadlines in the diagnostic build.
- [x] Compare every rendered desktop frame against 0.6, verify scaled poses and test texture coverage through wraps and skipped intervals. Retest the slowest frame.
- [ ] When a Roku is available, check the native texture lifecycle, actual memory pressure, holds and presentation timing. Desktop testing is the agreed scope for now.

## M8 · Refine the existing dinosaurs

- [x] 8A pilot. Model the Iguanodon head separately and compare the reference, original and revised profiles. Show the same idle and walk in the clearing at full scene size and enlarged.
- [x] Mike approved the Iguanodon direction. Build a separate Parasaurolophus study with its own crest, eye and bill. Check both meadow scales.
- [ ] Review the Parasaurolophus study, then continue with Ankylosaurus, Apatosaurus and Dryosaurus. Give each species its own head profile.
- [ ] 8B. Refine gaze, head turns, chewing, swallowing and pauses where they help the action read.
- [ ] 8C. Review feet, joints, neck transitions and hide detail in motion.
- [ ] 8D. Integrate approved changes, compare with the 0.6 recordings and rerun the 7A performance tests against 0.7.

## M9 · Optional cast expansion

- [ ] Agree on any additions before production. Check the spacing, behaviour and memory cost of each addition on the full route.

## M10 · Final profile, device tests and delivery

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

### M3 review gate · Superseded by the M4 go-ahead below

Stop here. Assess the weight of the crouch and recovery, repeated silhouette, softened cloned patches on the bank, fixed shadow shapes and visible 25-second test reset. Device model, OS, output mode, real cadence, startup, remote dismissal and idle relaunch are unverified. Next step is Mike's visual review and a physical Roku pass. No world extension or other species animation has started.

### 17 December 2026 · M2 visual review follow-up, build 00002

- [x] Fix the split tree line. The original 55 px fade blended parts of the same woodland at two speeds. The new mask in `tools/canopy.py` follows the nearer crowns and the spaces between branches. Rebuilt the hidden hillside from local samples and extended the opaque ridge backing to 272 px. The camera, 0.2× / 1× / 1.3× rates, dinosaur tracks and shot duration are unchanged.
- [x] Rebuilt the [25-second pan](review/pond.mp4), stills and both Roku ZIPs. The [10-second comparison](review/treeline-comparison.mp4) shows the previous build above the revision at the same time in the shot. Labels appear only in that comparison. The new release is 4,937,158 bytes with an estimated 20,646,008 decoded bitmap bytes before screen buffers.
- [x] Ran `tools/verify.py` against the packaged assets. It checks nine pairs of crown and lower-branch samples whenever visible and three distant landmarks through all 750 frames. The camera coverage, stable feet, water clipping, reset and repeatable build checks passed. FFmpeg decoded both review clips. Inspected representative frames across the full route. The reconstructed ridge is an approximation of obscured foliage. Physical Roku checks and the visual approval gate remain open.

### M4 · Started 17 December 2026

Mike approved starting the continuous landscape and deferred physical Roku tests until the end of the project. Keep those boxes open. Preserve the 0.3 pilot and use an animal-free 0.4 build to inspect the landscape. The design calls for 6,480 ground pixels in 180 seconds, constant speed of 36 px/s. Keep the approved 0.2× distant and 1.3× foreground rates. New meadow, grove, returning shore and understory assets were generated from text with built-in ImageGen. The supplied references stayed local.

### 18 December 2026 · M4 landscape review ready

- **Route** · [Three-minute preview](review/circuit.mp4), [10× pan](review/circuit-fast.mp4), [last ten seconds into first ten](review/shoreline-loop.mp4) and [six views](review/landscape.jpg). No actors are drawn in this build. Retained the 0.3 study and its complete animation separately.
- **Art** · The pond continues through the origin, with the actual transition into the existing pond artwork inside the opening view. Matched turf height and used irregular paths through foliage to join three new overlapping views. Added rooted foreground trees at the grove and clearing. Replaced a cut crown, softened the grass transitions and eliminated a hole found when keying the meadow. The underlying tree and grass samples are baked in world coordinates. Inspect the changing shade under the large tree at about 127 s and the shift in water glints on the return. Lighting and concealed areas are artistic reconstructions.
- **Depth** · The 1,296 px ridge, 6,480 px ground and 8,424 px foreground each advance one length per circuit. All use the same elapsed clock and wrap independently. The camera moves 36 ground px/s. Full-width opaque backing covers the alpha cutouts. Nine masks, three paths, two branch targets and three retained drinking marks are recorded in [staging data](art/route/staging.json). Masks are for compositing future animals and stay outside the current ZIP. Placement needs another check once the actual animals occupy these paths.
- **Native build** · `python3 tools/build.py --route` and `python3 tools/build.py --route --debug` create 0.4 ZIPs. BrighterScript 0.73.10 validated the new entry point. The release is 10,184,789 bytes. The largest image is 1,296 × 272 by width, the ground tiles are 720 × 720. At most four ground tiles are live including a forward neighbour. The other five stay offscreen and unloaded. The four tiles plus persistent ridge and foreground estimate 11,591,672 bytes decoded. Double buffering adds 7,372,800 bytes before Roku overhead.
- **Evidence** · `python3 tools/verify_route.py` with Pillow and NumPy reproduced the release byte-for-byte and checked coverage, staging and tile replacement. The desktop renderer exercised 5,401 positions including the first frame of the next lap and 541 at 10×, with nine replacements each. The wrap matched the first frame pixel-for-pixel. A sampled comparison against untiled layers passed through every tile transition. On this Mac the normal pass measured median 1.64 ms, p95 2.59 ms and longest replacement frame 21.03 ms, excluding encoding. These Python timings do not predict TV performance. FFmpeg decoded 5,400, 660 and 600 frames respectively. Reviewed the art joins and both sides of tile boundaries at full resolution, sampled the accelerated route and compared the frames on either side of the normal-speed wrap.
- **Hardware deferred** · The native cache loads the next PNG synchronously as a previous tile exits. It has substantial lead time before the image is needed, but decode work could still delay a frame. Test on target at the end, including device memory, activation, dismissal, sustained timing and soak. No physical device results are claimed.

### 18 December 2026 · Recovery check

No project build, render or verification job was still running. On `main` at `0a8827c`, the revised pilot and M4 work were present locally across 16 modified and 47 untracked files. Nothing was staged. Keep the untracked artwork, scripts, runtime files and review exports together with the tracked changes.

Rechecked both BrightScript projects and ran `tools/verify.py` and `tools/verify_route.py` in a temporary copy. All four release and debug ZIPs matched the originals by SHA-256. The 750-frame pilot passed its foot, water and tree checks. Both route speeds passed all nine tile replacements and returned to the exact opening pixels. Re-exporting with `tools/route_art.py`, `tools/route_layers.py` and `tools/route_preview.py --stills` reproduced all 16 route images, nine masks, both JSON files and the six-view sheet byte-for-byte. FFmpeg decoded all six review clips without errors.

### 18 December 2026 · M5 cast approved

Mike approved the landscape loop and selected the first four designs on the [cast sheet](review/cast.jpg). The [cast table](art/cast.md) assigns actions to 01 Parasaurolophus, 02 Ankylosaurus, 03 Apatosaurus, 04 Iguanodon and the retained 06 Dryosaurus. Keep 0.3 and 0.4 intact. Physical Roku checks remain deferred to the final device pass.

### 18 December 2026 · M5 desktop review ready

- [Full 0.5 circuit](review/wildlife.mp4) · [Four seven-second details](review/companions.mp4) · [Source, profile and scene](review/companions.jpg) · [Six frames](review/wildlife.jpg) · [Twenty seconds crossing the origin](review/wildlife-loop.mp4). The full clip is one lap. The crossing clip continues into lap two. FFmpeg decoded 5,400, 840 and 600 frames respectively at 30 Hz. Checked motion samples from each action, grass and trunk coverage, the branch contact and both sides of the returning pond.
- Reused the three Dryosaurus with their original contacts and clipped waves. The four new [Blender files](art/animals/) reopened with 60, 84, 96 and 60 absolute shape keys in cast order. The models use individual cross-sections, markings, limb paths and head geometry with the same orthographic view and sun. Reworked the neck curves after the first profile check. The views hidden in the source paintings are inferred. Armour, toe detail, body shadows and the stationary tail in the browsing shot merit visual review.
- Two Parasaurolophus cross the meadow. Ankylosaurus lowers its beak at the meadow edge. Apatosaurus takes a branch at (3502, 287) and moves the canopy locally. Its hip is at (3230, 535) to accommodate the projected neck length. Iguanodon walks behind the narrow trunk and the large buttress. The paths use level stretches of dry grass and new local grass edges. The clearing uses the original M4 trunk masks. The fixed lower body of the browser is shared across frames, so its action fits in one sheet.
- The [cast data](wildlife/cast.json) stores 15 Hz clip timings, anchors, stance and feeding events, legal transitions and schedules from seed 180126. Static animals keep individual clocks across the camera wrap. Walkers take complete strides and restart their paths off camera on a three-lap schedule. Adjusted the spacing of the meadow pair after a second-lap overlap test. Both pond crossings preserved registration, and all eight actors varied on the second pass.
- Built with `python3 tools/build.py --wildlife` and `python3 tools/build.py --wildlife --debug`. BrighterScript validated the extracted release. All six ZIPs from 0.3 through 0.5 rebuilt byte-for-byte in a separate working copy. The [0.5 release](dist/Dinosaur-Valley-0.5.zip) is 21,946,058 bytes. See [README](README.md) for the local render, pack and test commands. Blender's external cache and thumbnail writes were sandboxed. The actual projects and render sequences completed.
- `tools/verify_herd.py --exports` reconstructed all 300 new poses and checked 17,241 visible actor ticks across three passes. Travel per stride is 47.25 and 54 px for the meadow pair and 45 px for Iguanodon. The worst horizontal spread of a projected planted foot after root rounding was 0.94 px. The grazing and branch targets came within 0.34 and 0.47 px of their respective muzzle markers. Estimated peak resident PNGs are 53,768,504 bytes plus 7,372,800 for two HD buffers before runtime overhead. These estimates exclude decode transients and require a device check.

### 18 December 2026 · M6 desktop review ready

- [Effects off and on](review/motion-comparison.mp4) · [Twenty-second crossing](review/valley-loop.mp4) · [Two continuous laps](review/valley.mp4). The comparison shows the same poses and camera in each panel. The close-ups revealed a straight edge cutting into the Apatosaurus muzzle. Moved the branch behind the head in 0.6 and checked the bite again.
- Added twelve areas of changing reflected light, five occasional surface disturbances and nine foreground fern placements. Checked each water frame against the pond and inlet masks. Repositioned fronds that appeared detached in the first pass. The frond generator projects paired leaflets from bending stems with different wind phases. The branch follows the existing contact marker for fifteen animal ticks. The camera and animal schedules are unchanged.
- The desktop check used a real-time FFmpeg playback analysis of all 10,800 frames at 30 Hz and visual inspection of sampled frames and enlarged details. No black frames or freezes were detected. The largest adjacent change in average full-frame luma was 0.17 on an 8-bit scale. At the two crossings, 1,200 source frames passed camera registration and exposure checks. The 3,532 visible pond-animal comparisons matched the prior dry-bank pixels, including shadows. All 600 encoded crossing frames were compared to their corresponding source renders. A human sofa-distance review remains open.
- Kept the 36 px/s camera. Each lap includes at least one full eight-second drink and one full 4.8-second browse in view. Complete browsing actions start at 70.33 and 249.2 seconds in the recording.
- Built with `python3 tools/build.py --atmosphere` and `python3 tools/build.py --atmosphere --debug`. BrighterScript validated the assembled source. Ran `tools/verify_atmosphere.py --video` with the bundled Python and FFmpeg. All eight release and diagnostic ZIPs from 0.3 to 0.6 reproduced byte-for-byte in a separate copy, as did the regenerated effects. The [release](dist/Dinosaur-Valley-0.6.zip) is 23,808,372 bytes. The [README](README.md) includes the reproduction commands.
- The water sheet is released inland. Estimated peak live PNGs are 63,795,512 bytes plus 7,372,800 bytes for two HD buffers, excluding decoder and runtime overhead. The estimate is a device-test concern. Asset loading is still synchronous. No Roku performance result is claimed.

### M7A · Desktop pass complete

- Built the [0.7 release](dist/Dinosaur-Valley-0.7.zip) and [diagnostic package](dist/Dinosaur-Valley-0.7-debug.zip) from 0.6 with `python3 tools/build_7a.py` and its `--debug` option. Both reproduced byte-for-byte in an isolated build. The earlier ZIPs and atmosphere exports retained their checksums.
- Ran `python3 tools/verify_7a.py` and `python3 tools/profile_7a.py --laps 3`. All 16,200 desktop frames matched. Estimated peak PNGs plus two HD buffers fell from 71.2 to 52.4 MB. Frames over 33.3 ms fell from 16 to one. The remaining spike did not repeat in eight focused replays. See the [test report and limitations](review/7a/README.md).
- Next creative step is M8, reviewing the existing dinosaurs. Keep the native 7A checks, M6 sofa-distance review, earlier device checks and final one-hour soak open. Review the overall pace and watch for distracting repetition in the glints and ferns.

### M8A · Iguanodon study ready for review

- Built a separate [editable scene](art/animals/iguanodon-8a.blend) with a deeper skull, pale cheek, shaped lids, angled nostril and two curved beak plates. The supplied three-quarter artwork leaves the side profile open to interpretation. See the [comparison](review/8a/iguanodon.png), [motion detail](review/8a/comparison.mp4) and [full clearing](review/8a/clearing.mp4).
- Used Blender with `-P tools/iguanodon_8a.py -- bake`, followed by `python3 tools/review_8a.py` in the preview environment. The [README](README.md#iguanodon-study-8a) includes the commands. Reopened the saved model and verified all 60 key times. Foot contacts matched the original 60 poses. Both clips decoded to 360 frames at 30 fps. All changes in the uncompressed clearing comparison stayed within the front sprite region.
- The original model, supplied artwork and 0.7 ZIP retained their checksums. This is a desktop art review. No release package changed. Next, review the beak silhouette, eye and cheek at playback size before continuing with the other four.

### M8A · Parasaurolophus study ready for review

- After Mike approved the Iguanodon, rebuilt the Parasaurolophus crest, bill, cheek, eyelids and nostril in a [separate Blender scene](art/animals/parasaurolophus-8a.blend). The profile interprets the supplied three-quarter view. See the [comparison board](review/8a/parasaurolophus.png), [motion detail](review/8a/parasaurolophus-comparison.mp4) and [meadow playback](review/8a/meadow.mp4).
- Ran Blender with `-P tools/parasaurolophus_8a.py -- bake` and the preview Python with `tools/review_8a.py --parasaurolophus`. See [reproduction steps](README.md#parasaurolophus-study-8a). Reopened all 60 shape keys, checked their timeline positions and matched all foot contacts to the original. Both animals used all 60 poses during the 360-frame clip. The crest crosses the old sprite cut, so the study repacks both affected regions on the existing eight-pixel grid.
- The 0.7 ZIP, original model, reference and approved Iguanodon outputs retained their checksums. The study remains separate from the Roku build until integration. Next, review the meadow silhouettes and move to Ankylosaurus.
