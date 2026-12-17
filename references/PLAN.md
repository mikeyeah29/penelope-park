# Dinosaur Valley | Roku screensaver project plan

Build a standalone Roku TV screensaver that feels like watching a quiet wildlife documentary through a slowly moving window. The camera travels right past a pond, across a meadow and into woodland, eventually returning to the pond without a visible cut. Five distinct dinosaur designs live in this landscape. A viewer looking up a few minutes later should catch different behaviour.

## Start here, Codex

Read the repository instructions and inspect the existing project and all available references. Use this document as the task list. Implement the earliest unfinished milestone in the requested range. Tick tasks only when verified. Record the build command, evidence, unresolved issues and next task under Progress at the end. Keep hardware checks pending until someone actually runs the package on a Roku. Continue independent work when an asset or device is missing.

**First session goal** — deliver M1 through M3, including a viewable pond study, a sideloadable prototype and a concise report of any missing artwork or hardware checks. Review the result with Mike before producing the other four sets of animations. Preserve original files. Get approval before spending money, sending private artwork to external services or publishing.

## Inputs and defaults

- Put this file at the project root. Suggested locations are `references/pond-opening-to-meadow.webp` and `references/dinosaurs/` containing five images with any sensible filenames. Discover equivalent files elsewhere before asking for them.
- The landscape reference is 2048 × 682. A full-height 16:9 view covers roughly 1212 × 682 pixels. Start at its left edge to frame both long necks and the herd. A pan to the right has about 836 source pixels of travel. Extend the meadow for the full journey. Preserve proportions.
- Use the panorama for composition, light, colour and atmosphere. Use the five individual images for anatomy, markings, colour and distinctive silhouettes. The species and poses are unknown until the images are inspected. A still provides a design reference. Walking, drinking and feeding require additional poses or an animated model.
- Start at 1280 × 720 on the device, aiming for a stable 30 frames per second. Keep high-resolution masters and evaluate 1080p on the target TV after profiling. These are design targets. Record the actual model, OS version, resolution and performance.
- Deliver an offline, silent experience. Keep text, controls, clocks, logos and debug information out of the finished scene.

## M1 · Establish the look and cast

- [ ] Inspect the six references at full size. Make a contact sheet and a cast table with ID, filename, likely species or descriptive name, view angle, markings, scale, feeding style, proposed behaviour and missing views. Mark uncertain identifications.
- [ ] Choose a small herbivore with a clear side or three-quarter view for the pilot. If the cast lacks a suitable animal, flag the mismatch and prototype the best supported action.
- [ ] Create a clean pond background by reconstructing the areas hidden by the original animals, including shadows and reflections. Use available image editing tools. Keep a temporary reference crop for camera tests if clean artwork is pending.
- [ ] Compose one high-quality 16:9 still with the pilot animal at its intended screen size. Match the pale sky, hazy blue ridges, dark tree line, sunlit grass, bright highlights on the water and shaded foreground ferns. Compare it alongside the matching crop of the reference.
- [ ] Check the animal's feet, shadow, silhouette and waterline at TV size. Record what still looks pasted on and correct it before animating.

**Pass when** the cast is accounted for, the pilot looks grounded in the scene, and the bank is clean behind it. A temporary crop passes only the camera test.

## M2 · Prove the camera on Roku

- [ ] Build a minimal standalone BrightScript package. Use `screensaver_title` in the manifest and `RunScreenSaver()` in source. Omit the channel title and Main entry point. Roku screensavers cannot play video. Use the native 2D drawing API with double-buffered roScreen, roBitmap and roRegion. Confirm launch and rendering on hardware early.
- [ ] Add a reproducible build command that validates asset paths and creates a ZIP with manifest and source at its root. Exclude references, Blender projects, previews and development tools. Include sideload and preview instructions.
- [ ] Implement a 25-second left-to-right test pan across the original crop range. Use elapsed time, keep fractional positions internally and round consistently at draw time. For the pilot, restart the shot explicitly in test mode. M6 replaces this with the seamless route.
- [ ] Add separate distant hills and foreground foliage where clean layers exist. Start with hills moving at 0.2×, the bank at 1× and foreground foliage at 1.3×. Extend layers beyond the frame. Keep the dinosaurs, shadows and pond attached to the same ground coordinates.
- [ ] Sideload and preview via Roku's screensaver settings. Check automatic idle launch and dismissal with a remote button. Log frame times in development builds. If physical access is unavailable, supply the ZIP and exact test steps and keep the device result pending.

**Pass when** the TV shows a smooth pan without gaps, judder, drifting scenery or a blank launch. A desktop preview can support visual review while this check is pending.

## M3 · Make one dinosaur convincing

- [ ] Find or create a rigged model matching the pilot, or animate a sequence of carefully drawn poses based on the reference. Check reuse terms for external models. If only a still is available, identify the missing asset precisely and use a labelled temporary stand-in for integration.
- [ ] Match camera angle, sunlight direction, softness and ground plane in Blender or the chosen animation tool. Animate a relaxed stance, weight shift, neck lowering, muzzle contact, a brief drink, head lift, swallow and return to idle. Keep the feet planted. Avoid stretching or rotating the entire cutout.
- [ ] Render transparent frames at the intended display scale, initially sampling at 12–15 fps. Keep camera movement at the display target. Pack cropped frames into PNG sprite sheets with a stable foot anchor, per-frame offsets and durations. Store the muzzle contact frame and position.
- [ ] Add a soft contact shadow, a narrow strip of grass in front of the toes and a small ripple starting exactly at muzzle contact. Clip ripples to water. Check that the head reaches the water throughout the pan.
- [ ] Reuse the sequence for two or three individuals with different start times and pauses. Keep one looking up while another drinks. Avoid identical timing or evenly spaced animals.
- [ ] Deliver a 25-second review clip or playable local preview made from the same assets and timing as the Roku build, plus the updated ZIP. Include a close view of the contact moment. The clip is for review only.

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

Planning complete. Implementation has yet to start. The landscape was reviewed during planning. Inspect the five individual references when supplied. Record dated milestones, verified evidence and the next task here.
