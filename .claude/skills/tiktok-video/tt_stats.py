"""Real numbers of public TikTok videos, so topics are chosen by facts:  python3 -I tt_stats.py URL [URL ...]
Find the URLs with a web search limited to tiktok.com. Reads only the public video page; if a page gives nothing, skip it.
Prints: views | like rate % | shares | user | followers | date | country TikTok wrote | seconds | AI label | text"""
import re, sys, json, datetime, subprocess, time
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'; R = []
for u in sys.argv[1:]:
    if not re.fullmatch(r'https://www\.tiktok\.com/@[\w.\-]+/video/\d+', u): print('skipped, not a video link:', u); continue
    s = subprocess.run(['curl', '-s', '-L', '-m', '25', '-A', UA, '--', u], capture_output=True, text=True, errors='ignore').stdout; m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', s, re.S); time.sleep(1.5)
    it = (((json.loads(m.group(1)).get('__DEFAULT_SCOPE__', {}).get('webapp.video-detail', {}) or {}).get('itemInfo') or {}).get('itemStruct')) if m else None
    if not it: print('no data:', u); continue
    st, au = it['stats'], it.get('authorStats') or {}; v = int(st['playCount']); R.append((v, round(100 * int(st['diggCount']) / max(1, v), 1), st.get('shareCount'), it['author']['uniqueId'], au.get('followerCount'), str(datetime.date.fromtimestamp(int(it['createTime']))), it.get('locationCreated'), it['video'].get('duration'), it.get('aigcLabelType'), it.get('desc', '')[:60].replace('\n', ' ')))
for r in sorted(R, key=lambda r: -r[0]): print(' | '.join(map(str, r)))
