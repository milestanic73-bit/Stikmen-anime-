# Detail kit (Blender / Cycles)

The standard for every new video. Real path tracing, so shadows, reflections, skin and bounced light are physical, not faked.

```
bash detail_kit/setup.sh                      # once per session: Blender module, textures, people
cd detail_kit/blender
../.bv/bin/python t_road.py ../out/hero.jpg hero 432 768 12      # quick look (~1 min on 4 cores)
../.bv/bin/python anim_wheel.py ../out/wheel 1080 1920 32 0 90   # frames of a moving shot
../.bv/bin/python t_cap.py ../out/cap.jpg 420 480 16 4 front     # one person up close, 20 s
```

| file | what |
|---|---|
| `kit.py` | scene, camera, sun, fog, noise, mesh helpers, `poisson` + `scatter`, material DSL (`M`): `pbr`, `splat`, `cavity`, `wear`, `bump` |
| `people.py` | `person(name)`: real faces, skin, cloth. `aim`, `ik`, `key` (expressions), `bake(crease)` carves folds where elbows and knees bend; `cap(p)` puts an American trucker cap on the head (colours and printed lines are options) |
| `truck.py` | `truck(color, stripe, dirt, age, plate, state)`: every part separate; `pose(roll_=metres)` turns the wheels by true distance |
| `nature.py` | `rock`, `tree` (fractal), `twig`, `grass`, `clump` (ferns, bushes), `fallen` leaves, `water` (mirror + flow map + foam) |
| `scene_road.py` | worked example: US gravel road, creek crossing, pickup, owner. The header is the "technique -> place" table |
| `gpu_box.sh` | runs on a rented GPU box: installs Blender, renders with OptiX |
| `gen/cast_all.txt` | people that can be fetched with `gen/people.sh FOLDER PREFIX` |

## The 16 techniques and the function that does each
1 displacement `displace`, `rock`, `person.bake` · 2 procedural texture `M.pbr` · 3 alpha mask `m_leaf(tex=)`, hair · 4 fractal tree `tree` · 5 soft shadows `sun(soft=degrees)` · 6 planar reflection `water` · 7 flow map `water(flow=, stones=)` · 8 particles `spray`, `anim_wheel.parts` · 9 ambient occlusion `M.cavity` · 10 volumetric light `air` · 11 Poisson disk `poisson` · 12 splatting `M.splat` · 13 turbulence foam in `water` · 14 edge wear `M.wear`, panel attribute `ed` · 15 subsurface `person`, `m_leaf(trans=)` · 16 global illumination: Cycles bounces (`reset(bounces=)`)

## From frames to a video
`blender/seq.py` traces key frames with depth and motion vectors, `comp/` turns them into a 30 fps film and draws what does not need tracing:

| file | what |
|---|---|
| `comp/px.c` | the fast loops: motion field, in-between pictures, sprites, streaks, film look, edge smoothing |
| `comp/core.py` | reads key frames, cleans noisy glass, carries both key frames to the moment between them (`nearer`: with their change of depth), fills what neither has seen from what lies behind |
| `comp/comp.py` | `Film` (cameras, marks, wheels, panes), `Look` (one class per shot: light, haze, effects, grade), command line |
| `comp/fx.py` | lightning trees, rain, puffs, sparks, fire, `ripples` (rings that bend the mirror picture on water), `lift` (closes the gap between a stone and the soles on it), `Splash` (crown of water, breaks up into drops) |

How the pictures in between stay clean:
- The pixel filter and the blur of the lens mix the vectors of both sides some pixels deep along every outline. `clean` gives such a pixel the vector of clean ground of its own surface, `unmix` gives the background its own colour there. Without this a fast camera move draws barbs and ghosts round hats, ears and shoulders.
- Everything that stands still in the world takes its motion from depth and camera (`Film.world`, `still` in `px.c`), not from the traced vectors: exact to a hundredth of a pixel, also for thin bars, gaps between boards and letters on a sign, where the traced vectors are mixed.
- `sub = 3` (fast cars): the three moments of a frame are smeared along their own motion, so they make one trail and not three copies.
- A part that moves more than about 60 px between two key frames near a face or a hand still tears: give the shot its own key times (`sh['tt']`), down to every frame for beating hands. `lightning_7/tools/fast.py` finds these places, `half.py` finds frames whose light has only one of its two keys.
- Order of work for a shot that needs more keys: trace it as `NAMEx`, put `NAME` in `out/shots/hold.txt`, `shots.py` swaps it in when it is complete.

Several workers on one machine: the kernel shares the processor per session, not per process, so a renderer and a film maker started from two shells get half each. `echo -4 > /proc/PID/autogroup` (nice values) sets the shares.

Windows: `glass=True` a pane that travels with the camera, `glass='see'` a car seen from outside, `panes` windows of a still building, `case` a glass box the camera goes round. All need the depth of what is behind the glass, because half of the samples stop at the pane.

A project keeps its own looks (`lightning_7/comp/look.py`) and runs `python3 ../detail_kit/comp/comp.py comp out/seq OUT NAME[,NAME] [still f,f W H]`.

## Licences
People: Microsoft Rocketbox, MIT. Everything else is generated by the code here.
- **Two things at nearly the same distance** (a bumper above the road seen from the air, an arm before the chest, two legs passing) are told apart by their motion, not only by depth: `apart()`, `cut()`, `rims()` in `px.c`. The depth of a hidden point between two key frames comes from the camera (static things) or from its own surface around it (`spread()`), so the nearer thing always stays in front. Before that the rear of a truck, walking legs and hands tore between the key frames; with it 8-10 key frames a second are enough for walking and turning people.
- `lightning_7/tools/pool.py` draws all films that are older than their key frames, several at a time (`out/shots/workers`), `out/shots/first.txt` first; `touch out/shots/stamp` = draw everything again.
