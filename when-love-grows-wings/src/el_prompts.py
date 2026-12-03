"""ElevenLabs prompts (eleven_v4, voice Liora): the exact texts from script.py with light delivery tags.
Prints JSON [{id, prompt}] used to generate audio/voice/<id>.wav."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from script import SCENES, LETTER, OUTRO

VOICE_ID = "ApuKum9r0H3W3sf1xR2S"   # Liora - Warm & Elegant Narrator
MODEL = "eleven_v4"
TAGS = {   # delivery direction only; spoken words are unchanged
    "01": "[warmly]", "02": "[softly]", "03": "[tenderly]", "04": "[warmly]", "05": "[hopeful]",
    "06": "[warmly]", "07": "[softly]", "08": "[warmly]", "09": "[softly]", "11": "[hopeful]",
    "12": "[warmly]", "13": "[softly]", "14": "[tenderly]",
    "L01": "[warmly]", "L02": "[tenderly]", "L03": "[softly]", "L04": "[warmly]", "L05": "[tenderly]",
    "L06": "[softly]", "L07": "[emotional]", "L08": "[warmly]", "L09": "[softly]", "L10": "[softly]",
    "E1": "[softly]", "E2": "[emotional]", "E3": "[emotional]",
}
def prompts():
    out = [(s, en) for s, _, en, _ in SCENES if en] + [(i, en) for i, en, _ in LETTER] + [(i, en) for i, en, _, _ in OUTRO]
    return [{"id": i, "prompt": f"{TAGS[i]} {en}"} for i, en in out]
if __name__ == "__main__":
    p = prompts(); print(json.dumps(p, ensure_ascii=False, indent=0)); print(len(p), "lines", sum(len(x["prompt"]) for x in p), "chars", file=sys.stderr)
