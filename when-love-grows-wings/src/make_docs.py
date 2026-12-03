"""Writes render/When_Love_Grows_Wings_ES.srt (Spanish subtitles, same chunks as on screen) and docs/narration_script.md."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import build
from script import SCENES, LETTER, OUTRO
ROOT = build.ROOT
ev = build.timeline()
f = build.font("Inter-SemiBold.otf", 54)
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
rows = []
for s0, s1, es, letter in sorted(ev["subs"]):
    ch = build.split_sub(es, f, 1560); tot = sum(len(c) for c in ch); c0 = s0
    for c in ch:
        c1 = c0 + (s1 - s0) * len(c) / tot; rows.append((c0, c1 + (0.25 if c is ch[-1] else 0), "\n".join(build.wrap_balanced(c, f, 1560)))); c0 = c1
rows = [list(r) for r in rows]
for a_, b_ in zip(rows, rows[1:]): a_[1] = min(a_[1], b_[0] - 0.32)
with open(f"{ROOT}/render/When_Love_Grows_Wings_ES.srt", "w", encoding="utf-8") as o:
    for k, (a, b, t) in enumerate(rows, 1): o.write(f"{k}\n{ts(a)} --> {ts(b)}\n{t}\n\n")
vo = {i: t for t, i in ev["vo"]}
md = ["# When Love Grows Wings — narration script", "", "English narration (voice) · Spanish subtitles. Times = start in the final MP4.", ""]
for sid, fn, en, es in SCENES:
    if en: md += [f"**{sid}** `{ts(vo[sid])[:-4]}`  ", f"EN: {en}  ", f"ES: {es}", ""]
md += ["## Letter (on Becky's sheet)", ""]
for i, en, es in LETTER: md += [f"`{ts(vo[i])[:-4]}` EN: {en}  ", f"ES: {es}", ""]
md += ["## Closing reflection", ""]
for i, en, es, mom in OUTRO: md += [f"`{ts(vo[i])[:-4]}` ({mom}) EN: {en}  ", f"ES: {es}", ""]
md += ["## Final card", "", *[f"- {x}" for x in build.FINAL]]
open(f"{ROOT}/docs/narration_script.md", "w").write("\n".join(md) + "\n")
print(len(rows), "subtitles")
