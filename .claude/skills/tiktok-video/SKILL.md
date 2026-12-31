---
name: tiktok-video
description: Make, review or deliver a TikTok video for this channel (US market, 9:16, over 60 s, richly detailed 3D). Use for any new video, hook/title/cover, caption or quality check.
---

# Channel video standard

## Format
- 1080x1920, 30 fps, **65 s** (Creator Rewards needs > 60 s), no watermark.
- English text and VO. Every story original (style may be inspired by others, never copied).
- US market only: American topics, characters, places, props (road signs, plates, trucks, houses), US units and spelling, American editing style. No flags and no politicians as decoration.
- Pictures come from `detail_kit/` (Blender, path traced; see its README). Captions, HUD, voice, mix and assembly: copy the tools of the newest project (`lightning_7/`). Older pipelines: `stickman_2d/`, `engine_3d/`.

## Topic (choose by numbers, not by feeling)
- Offer 3 topics, each with facts from at least two sources, a 2-4 word title and measured views of similar videos: `python3 -I .claude/skills/tiktok-video/tt_stats.py URL...`
- Measured on 27 Dec 2026 (public pages, we see only the winners): young accounts with ONE format, "3D animated true story of one named person", 61-150 s, 1.5-2.7 videos a week, reached 90-350 thousand followers in 8-19 months and roughly 1.6-2.5 million views per video. The AI label did not stop them.
- What won: one person, one place, an absurd number (years, times, metres); an animal that saves someone. The first sentence says the absurd fact.
- Proposal to the owner (not yet agreed): ten videos in a row in this one format, 61-75 s, 2-3 a week, then compare.

## Detail standard (every video, whatever the topic)
Never "make it more realistic". Name the technique AND the exact place where it works.

1. Before building a scene, write its table at the top of the scene file: `technique -> exact place` for every subject the camera sees (worked example: `detail_kit/blender/scene_road.py`).
2. Go through all 16 and use each one that has a place in the scene: displacement, procedural texture, alpha mask, fractal tree, soft shadows, planar reflection, flow map, particles, ambient occlusion, volumetric light, Poisson disk scatter, texture splatting, turbulence, edge wear, subsurface scattering, global illumination.
3. Give each subject its real-life story. Minimum per subject:
   - **Vehicle:** separate parts with shut lines; rims with spokes, nuts and brake drum; tread and sidewall lettering; wheels turn by the true distance driven, front wheels steer, body bobs; mud thrown up behind each wheel, dust on top faces, clean wiper arcs, scratches on doors, chipped edges and rust on arches; tyre prints in soft ground, dust and grit behind the wheels; US plate.
   - **Person:** a real face (`people.py`), skin with pores and subsurface light, eyes that look at something, an expression that fits; cloth weave, folds at elbow, knee and waist, dirt at the hems; hands that really touch what they hold; weight on one leg, never a T-pose or stiff arms.
   - **Ground:** ruts, puddles, stones, litter; two or more materials that blend; nothing flat or evenly spaced.
   - **Building or room:** worn edges, stains under windows, cables, dust in corners, uneven light, objects that show someone lives there.
   - **Water:** mirror, flow around obstacles, foam only at edges and in wakes, wet line on the shore.
   - **Air:** haze and light shafts, dust in the light; distant things paler.
   - **Melted, burnt or torn things:** one flowing body (many small balls -> voxel remesh -> smooth, `slag()` in `new3/ankle/blender/set_k.py`): swollen rim, blisters, thick drops. No thin threads and no shiny stripes: at phone size they look like the legs of an insect.
   - **Stones:** hull -> subdivide -> smooth -> noise (`chip()` there), dark, many sizes; none right beside the main object, a wet highlight steals the look.
   - **Screens in a room:** matt; a mirrored shirt in a map looks like a fault.
4. Light like a film: low sun from the side or behind, a bounce board (`fill`) for faces, exposure set for the subject.
5. Check: a close-up still of every main subject at 100 % before rendering. If anything looks smooth, clean, floating or evenly repeated, it is not finished.

## Rendering (free, on the 4 cores here; the owner does not want Higgsfield or a rented GPU)
- `detail_kit/blender/seq.py` traces only key frames (720x1280, 4 spp, 7-12 per second of film, denser where something flies past the lens) with depth and motion vectors. `detail_kit/comp/comp.py` makes the 30 fps 1080x1920 film from them and adds lightning, fire, smoke, rain, sparks, glow and the film look. Copy `lightning_7/`.
- Order: sets in `blender/set_*.py` -> stills -> `tools/queue.sh` (key frames, 2-3 workers) and `tools/comps.sh` (film of each finished shot) -> `tools/plan.py` (ONE plan for cuts, effects and music) -> `tools/mix.py`, `tools/edit.py seg I N`, `tools/assemble.sh` -> `tools/review.sh`, `tools/quiet.py`.
- Time: a key frame takes 20-35 s indoors and about 80 s in a forest with two workers. 80 shots of one second need about 8-10 hours with three workers, corrections included, so start the queue as soon as the first set is approved and tell the owner the real time.
- Look at every film at 100 %, not only at stills: panes (`panes`, `glass`, `spot`, `case`), fast wheels, horizon, hair and hands in fast moves, and the mean brightness of each frame (it must be steady unless fire or lightning explains it).
- `python3 tools/fast.py OUT.jpg 8 3 NAMES` crops the in-between pictures where something moves fastest: torn hands, heads and rods hide there. More than about 60 px between two key frames near a face, or anything thin that flies: give the shot its own dense key times (`tt=[...]`, or `k=30` = every frame traced).
- A better version of a finished shot is traced as `NAMEx`; its name goes into `out/shots/hold.txt` and `tools/shots.py` swaps it in when it is complete. `tools/segs.py 20` cuts each part of the video as soon as its shots are final.
- Lamps that blink: at most three times a second and every state at least four frames long (also police lights and alarms).
- The hand that acts is never hidden by another person, and a tool without a hand on it stays outside the picture.
- Boots, faces and hands stand on real contact: check soles against stones with the camera low (`fx.lift` closes a small gap), rings on water are bent light (`fx.ripples`), never drawn lines.

## Hook (HOOK 2.0)
- Giant 2-4 word text from frame 0, a sound hit at 0.0 s, action or zoom immediately; never a static or sad/slow open.
- One title only in the opening: no badge, no second caption next to it; each word of it lights up when it is spoken.
- "You" framing. Strong formats on this channel: concept labels above heads (EGO / MOTIVATION / DISCIPLINE), a curiosity object (roster/list), split-screen contrast (DAY 1 vs DAY 30), family tag CTA ("tag the one who...").
- Worth testing: "IN THIS WORLD / IN THIS TOWN, [one absurd rule]" series with a giant object on the cover, brighter colorful scenes.
- Losers so far: dark abstract covers, slow sad opens.
- Measured on this channel (TikTok's own numbers, 29 Dec 2026): HIT 7 TIMES (78 s) had 211 views in 12 hours, 13.2 s average (17 %), 7 % to the end, biggest loss at 0:01; 43 % US + 15 % UK, 75 % aged 18-34, 65 % men, 99 % non-followers, 6 likes, 0 shares. The market is right, the opening is the weak spot (small sample). It cut at 0:01 from a face to a small man far away.
- So: the strongest moment of the story is the FIRST picture and happens within 0.2 s, the title stands above it and covers nothing, no shot in the first 3 s is dark, calm or shows somebody small, then the story starts from the beginning and reaches that moment again.

## Edit
- Cuts every ~1-2 s, zoom in/out, punch-ins, zoom-blur transitions. Camera always moves in 3D.
- No shot longer than 1.5 s, a new angle every time. Captions: one line in the middle, word by word, white with the spoken word yellow; every other voice gets its own colour (red first). Extra facts only at the top.
- Every text stays where TikTok covers nothing: x 60-950, y 130-1500 (its buttons are on the right, the post text is at the bottom). The answer boxes of the last question need it most.
- One question to the viewer in the middle, one at the end that makes them pick a side ("the luckiest man in America, or the unluckiest?"). Never "comment yes or no".
- True order of events, each with its own true consequence (check every year against two sources). Progress markers (strikes, altitude, days) stay on the screen to the last frame.
- The picture proves the sentence: whoever acts in the sentence moves first and hardest in the picture, above all in the first five seconds ("one of them grabbed his hand" must show HIS fingers snapping shut around a glove that hangs still).
- A counter only runs forward. A jump back in time gets a label in its place ("60 HOURS EARLIER", "BACK IN THE WRECK"), never numbers that run backwards.
- When the narrator says dark, it is dark: only a thin rim of light on the person until somebody switches on a lamp, and that is the moment the room appears.
- An explanation (physics, numbers) lasts at most about five seconds, with something new to see every second. Whip or zoom blur between two shots lasts at most two frames (one before the cut, one after it).
- The climax gets the most time: suspense first (something moves behind him), then the hit in slow motion, then a funny last beat.
- Whoever is hit finishes the move: knees give way, hands catch the fall, smoke stays. Never one held pose.

## Critic (every video)
- A second Claude checks the work: agent `.claude/agents/video-critic.md`, started with the Agent tool at five gates: text and facts (before the voice is recorded), voice, stills (before the long render), first edit, finished file. It gets paths, script, fact list and its own last list, nothing else.
- Every A and B fault is repaired and shown to it again. The owner gets the video only after PASS at gate 5.

## Quality gate (before any delivery)
- The scene's technique table is complete and each entry is visible in a still.
- Contact sheet of every cut, check it yourself.
- `tools/glitch.py VIDEO OUT.jpg` finds single frames that do not belong between their neighbours; look at each one (lightning flicker is fine).
- No character clipping through objects or each other; punches are real arm punches; lifts use correct form (no crossed legs/arms).
- People, enlarged, in the first, middle and last frame of every shot: both hands visible on the tool they hold and never inside the body; the head against something of another brightness, no pole, trunk or branch growing out of it.
- The same place looks the same in every shot (mist, light, weather, buildings).
- Americans drive on the right: a car that comes towards the camera is in the LEFT half of the road, on the near lane of a road seen from the side cars go left to right, a patrol car stops on its own right shoulder. `flip=1` in plan.py mirrors a shot (only when no writing is in it).
- A car that fills the picture needs all of it: wheels that turn, sills, arches. The simple car is only for far away.
- The hand that pays, holds or cuts comes in from the side, never between the camera and what it does.
- The line of a label ends on the edge of the part it names and leaves the print on it readable; the label stands beside the part and moves with it.
- A broken thing looks broken the same way in every shot (melted ends on the ground = melted ends on the table).
- Correct exposure: nothing blown out or too dark.
- Never deliver a video unless it is post-ready. Quality over time and cost.

## Audio
- Narrator: ElevenLabs "Maximus" (6Mji9XXj7rDk1fdwYIhZ), high and low tones, never flat; the hook about 3 LU louder than the rest; no silence anywhere, music under everything.
- The voice stays natural: expressive, never shouting, never a clipped syllable. Cut a take only inside real pauses (`tools/voice.py`), start every caption word at its first sound (`tools/onsets.py`), let effects step back under each word (`CLEAR` in `tools/mix.py`).
- A second voice belongs to the person in the picture (a woman at the desk speaks with a woman's voice).
- Softest words: `TRIM` in text.py for the voice, `QUIET` in plan.py for the music alone; aim at 5 dB and more over the rest.
- A recorded sound hits when the thing is seen, not when the file begins: many takes are silent or only tick before the loud moment (the ankle film: money .6 s, charger .3 s late). After the plan and before every critic run `python3 tools/late.py FILM`, look at each line with an arrow next to its frame, and set `STARTS` to the hit.
- Sharp s sounds: `DEESS` in the film's `plan.py` (it works after the compressor). A knock, a step, a hit is one sound per contact, cut to the frame of the contact.
- Before delivery run free speech recognition on the FINISHED file (`tools/asr.py`): 100 % of the script must be heard.
- ElevenLabs (paid account) for VO, music, SFX; SFX synced to action; loudness -14 LUFS (`loudnorm I=-14`). The music is new for every video and written for its story; narrator and caption style stay the same.
- Warn the owner when any AI tool's credits run low before starting a video. Higgsfield is not used.

## Delivery
- Final: H.264 ~10 Mbps, `-movflags +faststart` (~70-80 MB for 65 s); owner watches in the Claude iOS app. No extra "lite" versions unasked.
- With every video: caption, ~8 hashtags, cover title (2-4 words), pinned first comment, post time (19:00 New York).
