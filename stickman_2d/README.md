# Stickman TikTok pipeline (EGO + EXCUSES + OVERTHINKING)

Format: 1080x1920, 30fps, ~60-65s, black bg + white/red line-art buff stickmen, kinetic text,
cuts every ~1s, aggressive female VO (ElevenLabs voice "Beth" y3UNfL9XC5Bb5htg8B0q, model eleven_v4),
all pauses cut to <=0.13s, swear words: 1 letter censored on screen (FXCK), muted in audio + bass hit.

## Folders
- ego/, excuses/, overthink/ : one project each (overthink = newest, best template: cuts ~1.1s, TABLE with camera variants)
  - www/lib.js      : helpers, buff stickman (buff), poses (P), popLine (word-by-word text), crown, bubble, panel
  - www/scenes.js   : the video. TABLE/setup = cuts keyed to word indices; one function per cut; renderCover()
  - www/engine.html : loads fonts + words.json, exposes grab(t) / grabCover()
  - www/words.json  : word timestamps AFTER pause cutting
  - tools/tighten.py: cut pauses -> vo_tight.wav + words.json   (python3 tighten.py in.mp3 words_raw.json out.wav words.json 0.12)
  - tools/sheet.mjs : contact sheet of all cuts for review
  - tools/render.mjs: renders frames -> out/video_noaudio.mp4 (+ out/meta.json)
  - tools/audio.py  : VO + synthesized trap beat + SFX + censoring -> out/mix.wav
  - tools/cover.mjs : thumbnail -> out/cover.png
  - vo/             : raw takes, words_raw.json (ElevenLabs scribe), vo_tight.wav

## Steps for a new video
1. Write script (~200 words), generate with ElevenLabs (voice above, eleven_v4, [angry]/[intense]/[shouting] tags).
2. Transcribe take with scribe -> words_raw.json; run tighten.py.
3. Copy a project, rewrite www/scenes.js (TABLE of cuts by word index), serve www/ with python http.server (port in tools/*.mjs).
4. node tools/sheet.mjs <out.jpg> 0.85  -> review; node tools/render.mjs; python3 tools/audio.py
5. ffmpeg mux with loudnorm I=-14, node tools/cover.mjs.
Requires: node + playwright chromium, ffmpeg, python3 numpy, fonts in www/fonts.

## Rules agreed with the user
- Hook with a swear in the first second; max 2 swears (start + end); on screen censor ONE letter (FXCK); audio: muted + bass hit (Creativity Program).
- Voice pauses cut (0.12-0.23s), never long pauses; video must be > 60s (Creativity Program).
- Cuts every 1-2s (avg ~1.1s, max 2s). Original script (Goggins-style tone, but not his trademark phrases).
- Deliver: final mp4 + cover.png + caption + 8 hashtags + pinned first comment. Post 1:00 AM Bosnia time (7 PM ET).
- Topics done: EGO, EXCUSES, OVERTHINKING. Ideas left: SCROLLING, COMFORT, SNOOZE/5AM, SILENCE.
