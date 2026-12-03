"""Writes the bilingual SRT and the narration script from the master timeline."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from script_data import LINES, LETTER, TITLE_EN, TITLE_ES, FINAL_TEXTS, FANDOM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f"{ROOT}/render/timeline.json")); SC = {s['name']: s for s in T['scenes']}
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
LT = {l[0]: l for l in LETTER}
ev = [(7.6, 11.2, TITLE_EN, TITLE_ES)]
for c in T['cues']:
    if c['id'].startswith('L'):
        l = LT[c['id']]; f = [f for f in T['letter'] if f['id'] == c['id']][0]
        ev.append((c['t'] - 0.3, SC['s18']['start'] + f['t1'], l[1], l[2]))
    else:
        en, es = LINES[c['id']]; ev.append((c['t'] - 0.25, c['t'] + c['d'] + 0.8, en, es))
s20 = SC['s20']['start']
ev += [(s20 + 16.4, s20 + 21.0, *FINAL_TEXTS[0]), (s20 + 21.2, s20 + 25.4, *FINAL_TEXTS[1]), (s20 + 25.6, s20 + 33.0, FANDOM, "")]
ev.sort()
with open(f"{ROOT}/render/A_Little_Magic_From_Far_Away.srt", "w", encoding="utf-8") as f:
    for i, (a, b, en, es) in enumerate(ev, 1):
        f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{en}\n" + (f"{es}\n" if es else "") + "\n")
with open(f"{ROOT}/docs/narration_script.md", "w", encoding="utf-8") as f:
    f.write("# A Little Magic from Far Away — Narration script\n\nNarración en inglés (voz femenina). Español = texto en pantalla.\n\n")
    f.write("| Time | Line | English (narrated) | Español (en pantalla) |\n|---|---|---|---|\n")
    for c in T['cues']:
        en, es = (LT[c['id']][1], LT[c['id']][2]) if c['id'].startswith('L') else LINES[c['id']]
        f.write(f"| {ts(c['t'])[:8]} | {c['id']} | {en} | {es} |\n")
print(len(ev), "subtitle events")
