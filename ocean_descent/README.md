# Ocean descent (36,000 ft fall)
Code-built three.js video, 86.7 s. `proj/www`: `sea.js` (water, materials, lofting), `fish.js` (creatures), `diver.js`, `m_sea.js` (locations + cameras), `engine.html` (captions, depth HUD).
Steps: `tools/tighten.py` → `tools/spec.py` → `proj/render.mjs` → `tools/mix.py` → `tools/assemble.sh` (server: `python3 -m http.server 8792` in `proj/`).
Not in git: `sfx/`, `vo/` audio, `proj/aq/` (reef props and small fish from Google's WebGL Aquarium, BSD-3), `proj/assets` (link to `../engine_3d/assets`).
