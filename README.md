# Stikmen anime: TikTok animation pipelines

Two working pipelines that render 1080x1920 TikTok videos from code (three.js / canvas in headless Chromium via Playwright, ffmpeg for encode and mux).

| Folder | What it is | Status |
|---|---|---|
| `stickman_2d/` | 2D line-art buff stickmen on black, kinetic word-by-word text, aggressive VO, cuts ~1 s. Projects: `ego/`, `excuses/`, `overthink/` (newest, best template). See `stickman_2d/README.md`. | Tested: OVERTHINK contact sheet renders |
| `engine_3d/` | 3D engine (three.js 0.170, ACES, shadows, Ready Player Me avatars + ~40 animation clips, 17 scene modules: arena, street, room, city, airport...). See `engine_3d/README_TOOLKIT.md`. | Tested: stills render |

Missing: the 3D mocap stickman pipeline (`stick.js`, THE CLIMB / THE LIST / WINTER ARC...). Add it under `stickman_3d/` when the backup zip is found.

## Setup in a new cloud session

```bash
bash setup.sh
```

Installs node deps for `engine_3d`. Playwright + Chromium are preinstalled in Claude cloud sessions; each `pw.mjs` resolves it from `/opt/node-tools`.

## Quick test

```bash
# 2D
cd stickman_2d/overthink/www && python3 -m http.server 8773 &
cd .. && node tools/sheet.mjs /tmp/sheet.jpg 0.6
# 3D
cd engine_3d && python3 -m http.server 8765 &
node st2.mjs 0,5,10 0.5 360 640 /tmp/st 3
```
