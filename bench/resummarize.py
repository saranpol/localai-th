#!/usr/bin/env python3
"""Recompute summary medians with a true median (mean of the two middle values when the count is even)
and apply hand-checked marks from data/marks.json (math final answers read by a person)."""
import glob, json, os, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
marks = json.load(open(os.path.join(HERE, "../data/marks.json")))
med = lambda xs: round(statistics.median(xs), 2) if xs else None
for f in glob.glob(os.path.join(HERE, "results/*.json")):
    if os.path.basename(f).startswith("power_"): continue
    d = json.load(open(f)); ok = [r for r in d["runs"] if "gen_tok_s" in r]; s = d["summary"]
    s["median_gen_tok_s"] = med([r["gen_tok_s"] for r in ok])
    s["median_prefill_tok_s"] = med([r["prefill_tok_s"] for r in ok])
    s["median_thai_chars_per_s"] = med([r["thai_chars_per_s"] for r in ok if r["thai_chars"] > 20])
    for k, v in marks.items():
        if d["model"] in v["marks"]:
            s[k + "_correct"] = v["marks"][d["model"]]
    json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
    print(d["model"], s["median_gen_tok_s"], s["median_thai_chars_per_s"], s.get("math_correct"), s.get("culture_correct"))
