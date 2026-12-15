# Marshall 3D toolkit (three.js → MP4, 9:16)

Engine used for "The Missing Cryptoqueen" (German version). Unzip into a working directory, then:

```bash
cd proj && npm install three@0.170 topojson-client world-atlas   # restores node_modules
nohup python3 -m http.server 8765 > /tmp/http.log 2>&1 &              # serve from proj/
```

Chrome: `/usr/bin/google-chrome` (or Playwright's chromium) with `--use-angle=swiftshader --enable-unsafe-swiftshader`.
Playwright import used by the scripts: `/opt/npm-tools/node_modules/playwright/index.mjs`; change the path if it differs.

## Layout
- `www/engine.html`: loads `shots.json`, lazily builds one module at a time, exposes `window.renderAt(T, q, idx)`. Draws vignette and German overlays: `place` pill, `label` lower-third, `big` counter.
- `www/lib.js`: renderer (ACES, sRGB, PCF shadows), `camPath`, `makeAvatar`, `inPlace`, `aimBone`, coins, overlays, `tintSkin`, `sitPose`.
- `www/chars.js`: `makeRuja(outfit, clip)`, `makeMale(kind)`, `makeFemale(kind)`, `headshot()`. Uses Ready Player Me avatars in `assets/` and RPM animation-library clips `assets/anim_*.glb`.
- `www/m_*.js`: scene modules. Each exports `build(variant)` returning `{scene, camera, bloom, exposure, frame(shot,t,dur), overlay?, ensure?}`.
  - arena, airport, clouds, fbi, street, map, doc, screen, city, room, network, sea, campus, vault, uganda, plane, court
- `make_shots.py`: the SPEC (sentence index → shots with weight, variant, cam, overlays). Shots are split by narration timing (`vo/sents.json`) and written to `www/shots.json`.
- `vo/align.py` and `vo/trim.py`: align sentences to pauses, compress silences, produce `sents.json` and the trimmed voice.
- `st2.mjs`: stills for review. Run `node st2.mjs <idx list | mod:cam> <fracs> <w> <h> <outdir> <max>`, then `python3 sheet.py dir out.jpg cols`.
- `render_shots.mjs`: `node render_shots.mjs <idx list> 720 1280` writes `out/shots/NNN.mp4`.
- `status.py`: lists done and to-do shots.
- `assemble.sh`: concatenates the shots, upscales to 1080x1920 (lanczos) and muxes `vo_final.wav`.

## Quality rules that made it work
- One cut per narration sentence, 2–6 s shots. Camera always moves (slow dolly, push-in or orbit).
- No interpenetration:
  - Rejection sampling for spawn positions.
  - Stacking for coins and props.
  - Poisson-disc crowd spacing of 0.62 m, with aisles cleared for cameras.
  - Characters keep at least 0.85 m spacing.
  - Clamp walkers before walls and doors.
  - Paper curl is only upward.
- Deterministic physics at 120 Hz with a seeded rng, so any frame renders identically.
- Light per scene: no `scene.environment` outdoors. Exposure is about 0.6–0.8 for close-ups of paper or screens.
- Screens are portrait canvases (1080x1600 / 1080x1920) so UI is not cropped in 9:16.
- Review every shot with stills before the full render. Render the full video only once at the end.
