# 24 hours left (last day of the dinosaurs)
Code-built three.js video, 89.7 s, 87 shots. AI pictures are used only as textures; every animal, place and effect is 3D code.
- `gen/`: picture → 3D animal (`python3 gen/build.py trex|rexhead|trike|edmo|anky|mammal`; hand-traced outlines in `specs.py`). Output goes to `proj/www/models/`.
- `proj/www`: `dino.js` (skin, gaits), `act.js` (walkers, human, pterosaur, debris), `world.js` (sky, ground with cracks, water, forest, particles, fire), `m_dino.js` (hook, swamp, clearing, jaws), `late.js` (night, space, impact, quake, wave, glass rain, fossil, fire, darkness, burrow, dawn), `engine.html` (captions, countdown clock).
- Steps: `tools/tighten.py` → `tools/spec.py` → `proj/render_all.sh` → `tools/mix.py` → `tools/assemble.sh` (server: `python3 -m http.server 8793` in `proj/`). Quick stills: `proj/try.py`, `proj/stills.sh`.
- Not in git: `sfx/`, `vo/` audio, `gen/raw/` pictures, `proj/www/tex/`, `proj/www/models/`, `proj/assets` (link to `../engine_3d/assets`).
