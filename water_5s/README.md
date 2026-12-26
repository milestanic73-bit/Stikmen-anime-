# 5 seconds without water
Code-built three.js video, 74.9 s, 73 shots. Every place, ship, animal and wave is 3D code; public-domain world maps and AI pictures are used only as textures.
- `gen/tex.py`: ship, plane, cliff, sky and seabed textures plus wet/dry Earth maps (needs the PyPI package `basemap-data`).
- `proj/www`: `kit.js` (cruise ship, airliner, planet, abyss, beach props, bubbles), `world.js` (sky, vanishing sea, splashes, foam), `m_water.js` (Atlantic: ship and abyss), `m_later.js` (deck, Earth, river, falls, plane, pool, coast, wrecks, ridge, trench, falling whales, underwater, eruption, body), `engine.html` (captions, "ocean returns in" clock). `lib.js`, `act.js`, `dino.js` come from `dino_lastday`, `sea.js` and `fish.js` from `ocean_descent`.
- Steps: `tools/tighten.py` → `tools/patch_vo.py` (louder "Gone.", lifts quiet words) → `tools/spec.py` → `proj/render_all.sh` → `tools/mix.py` → `tools/assemble.sh` (server: `python3 -m http.server 8794` in `proj/`). Quick stills: `proj/try.py`, `proj/stills.sh`.
- Not in git: `sfx/`, `vo/` audio, `proj/www/tex/`, `proj/assets` (link to `../engine_3d/assets`), `proj/aq` (link to `../ocean_descent/proj/aq`).
