#!/usr/bin/env python3
"""Same Thai prompts, Qwen3 8B 4-bit, through mlx-lm (LM Studio's Mac engine). Compare with Ollama qwen3:8b results."""
import json, os, statistics, sys
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler
sys.path.insert(0, os.path.dirname(__file__))
from bench import PROMPTS
import mlx_lm
model, tok = load("mlx-community/Qwen3-8B-4bit")
rows = []
for name, prompt in PROMPTS[:4]:
    msgs = [{"role": "user", "content": prompt}]
    text = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=False, tokenize=False)
    resp = None
    from mlx_lm import stream_generate
    for r in stream_generate(model, tok, text, max_tokens=700, sampler=make_sampler(temp=0.0)):
        resp = r
    rows.append({"name": name, "gen_tps": round(resp.generation_tps, 1), "prompt_tps": round(resp.prompt_tps, 1), "peak_gb": round(resp.peak_memory, 2), "tokens": resp.generation_tokens})
    print(rows[-1], flush=True)
here = os.path.dirname(os.path.abspath(__file__))
oll = json.load(open(os.path.join(here, "results/qwen3_8b.json")))
oruns = {r["name"]: r for r in oll["runs"]}
out = {"ver": mlx_lm.__version__, "prompt": "คำถามภาษาไทย 4 ข้อแรกของชุดทดสอบ ค่ากลาง",
       "mlx_tps": statistics.median(r["gen_tps"] for r in rows),
       "ollama_tps": statistics.median(oruns[r["name"]]["gen_tok_s"] for r in rows),
       "mlx_peak_gb": max(r["peak_gb"] for r in rows), "rows": rows}
json.dump(out, open(os.path.join(here, "../data/mlx.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False))
