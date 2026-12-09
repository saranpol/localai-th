#!/usr/bin/env python3
"""Write a blind grading packet: model names replaced by letters (shuffled). Key saved separately."""
import glob, json, os, random, string, sys
sys.path.insert(0, os.path.dirname(__file__))
from bench import PROMPTS

HERE = os.path.dirname(os.path.abspath(__file__))
files = sorted(f for f in glob.glob(os.path.join(HERE, "results/*.json")) if not os.path.basename(f).startswith("power_"))
random.seed(20261209)
random.shuffle(files)
key, parts = {}, ["# Blind grading packet\n"]
for (name, prompt) in PROMPTS:
    parts.append(f"- **{name}**: {prompt}\n")
for i, f in enumerate(files):
    d = json.load(open(f))
    L = string.ascii_uppercase[i]
    key[L] = d["model"]
    parts.append(f"\n\n## Model {L}\n")
    runs = {r["name"]: r for r in d["runs"]}
    for name, _ in PROMPTS:
        r = runs.get(name)
        if not r or "output" not in r:
            parts.append(f"\n### {name}\n(no answer: timed out after 15 minutes)\n")
            continue
        out = r["output"]
        cut = " …[cut by grader packet]" if len(out) > 1500 else ""
        trunc = " (hit the 700-token limit)" if r.get("done_reason") == "length" else ""
        parts.append(f"\n### {name}{trunc}\n{out[:1500]}{cut}\n")
open(os.path.join(HERE, "packet.md"), "w").write("".join(parts))
json.dump(key, open(os.path.join(HERE, "packet_key.json"), "w"), indent=1)
print(len(files), "models")
