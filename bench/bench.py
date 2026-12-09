#!/usr/bin/env python3
"""Benchmark Ollama models on this Mac with the same Thai prompts.

Usage: python3 bench.py <model> [<model> ...]
Writes results/<model-slug>.json with raw timings, outputs, ollama ps and memory.
"""
import statistics, json, os, re, subprocess, sys, time, urllib.request

HOST = "http://127.0.0.1:11434"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)

ARTICLE = (
    "การไฟฟ้าส่วนภูมิภาคคิดค่าไฟบ้านแบบอัตราก้าวหน้า หมายความว่ายิ่งใช้ไฟมาก หน่วยที่เกินขั้นถัดไปจะแพงขึ้น "
    "นอกจากค่าพลังงานไฟฟ้าแล้ว ในบิลยังมีค่าบริการรายเดือน ค่าเอฟที ซึ่งปรับทุกสี่เดือนตามต้นทุนเชื้อเพลิง "
    "และภาษีมูลค่าเพิ่มร้อยละเจ็ด บ้านที่เปิดเครื่องปรับอากาศทั้งวันในหน้าร้อนจึงมักพบว่าบิลเดือนเมษายนสูงกว่าเดือนธันวาคมเกือบเท่าตัว "
    "วิธีประหยัดที่ได้ผลจริงคือ ตั้งอุณหภูมิแอร์ที่ยี่สิบหกองศา ล้างแผ่นกรองทุกเดือน ปิดเครื่องใช้ไฟฟ้าที่เสียบปลั๊กทิ้งไว้ "
    "และเลือกเครื่องใช้ไฟฟ้าที่มีฉลากประหยัดไฟเบอร์ห้า ส่วนคอมพิวเตอร์ที่เปิดทำงานตลอดยี่สิบสี่ชั่วโมง เช่น เครื่องที่ใช้รันโมเดลปัญญาประดิษฐ์ "
    "ควรคำนวณกำลังไฟเป็นวัตต์ คูณจำนวนชั่วโมงต่อวัน แล้วหารด้วยหนึ่งพันเพื่อได้หน่วยต่อวัน ก่อนคูณด้วยค่าไฟเฉลี่ยต่อหน่วย "
    "หลายคนประเมินค่าไฟของการ์ดจอต่ำเกินไป เพราะดูแค่ตอนเครื่องว่าง ทั้งที่ตอนประมวลผลเต็มที่การ์ดจอบางรุ่นกินไฟหลายร้อยวัตต์"
)
TRANSLATE = (
    "Running a language model on your own computer keeps your data private and costs nothing per message, "
    "but the first answer can take a few seconds while the model loads into memory. If your laptop has 16 GB "
    "of memory, a model with seven to eight billion parameters is usually the sweet spot between speed and quality."
)

PROMPTS = [
    ("explain", "อธิบายให้นักเรียน ม.2 เข้าใจว่าทำไมท้องฟ้าถึงเป็นสีฟ้า ไม่เกิน 4 ประโยค"),
    ("write", "เขียนข้อความ LINE ถึงหัวหน้า ขอเลื่อนส่งรายงานจากวันศุกร์เป็นวันจันทร์ เพราะรอตัวเลขยอดขายจากฝ่ายบัญชี ให้สุภาพ สั้น ไม่เกิน 5 บรรทัด"),
    ("summarize", "สรุปบทความต่อไปนี้เป็น 3 ข้อสั้น ๆ เป็นภาษาไทย\n\n" + ARTICLE),
    ("translate", "แปลเป็นภาษาไทยที่อ่านเป็นธรรมชาติ ไม่ต้องอธิบายเพิ่ม\n\n" + TRANSLATE),
    ("math", "ร้านขายเสื้อยืดตัวละ 250 บาท มีโปรซื้อ 3 แถม 1 ถ้าต้องการเสื้อ 10 ตัว ต้องจ่ายเงินน้อยที่สุดกี่บาท อธิบายวิธีคิดสั้น ๆ"),
    ("thai_culture", "วันลอยกระทงตรงกับวันอะไรตามปฏิทินจันทรคติไทย และคนไทยนิยมทำอะไรในวันนั้น ตอบ 2-3 ประโยค"),
]

THAI = re.compile(r"[฀-๿]")
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")
OTHER_SCRIPT = re.compile(r"[Ѐ-ӿ؀-ۿऀ-ॿ຀-໿]")  # Cyrillic, Arabic, Devanagari, Lao
THINK = re.compile(r"<think>.*?</think>", re.S)


def post(path, body, timeout=900):
    req = urllib.request.Request(HOST + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:
        return f"ERR {e}"


def mem_free_pct():
    m = re.search(r"free percentage: (\d+)%", sh("memory_pressure"))
    return int(m.group(1)) if m else None


def checks(name, text):
    t = text.replace(",", "")
    if name == "math":
        return {"correct": bool(re.search(r"2000\s*บาท|2000(?!\d)", t))}
    if name == "thai_culture":
        return {"correct": bool(re.search(r"15\s*ค่ำ|สิบห้าค่ำ|เพ็ญ", t)) and bool(re.search(r"เดือน\s*12|เดือนสิบสอง|เดือนยี่", t)),
                "says_month12": bool(re.search(r"เดือน\s*12|เดือนสิบสอง", t))}
    return {}


def run(model):
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", model)
    # unload everything first for a clean cold-load number
    sh("ollama stop $(ollama ps | awk 'NR>1{print $1}') 2>/dev/null")
    time.sleep(2)
    res = {"model": model, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "mem_free_before": mem_free_pct(),
           "options": {"temperature": 0, "seed": 42, "num_predict": 700}, "runs": []}
    think_capable = any(k in model for k in ("qwen3", "deepseek-r1", "gpt-oss", "typhoon2.5", "typhoon2.1", "gemma4"))
    # cold load + warmup (excluded from speed stats, kept for load time)
    t0 = time.time()
    w = post("/api/generate", {"model": model, "prompt": "สวัสดี ตอบสั้น ๆ", "stream": False,
                               "options": {"num_predict": 20, "temperature": 0}, **({"think": False} if think_capable and "gpt-oss" not in model else {})})
    res["cold_load_s"] = round(w.get("load_duration", 0) / 1e9, 2)
    res["warmup_wall_s"] = round(time.time() - t0, 2)
    res["ollama_ps"] = sh("ollama ps")
    for name, prompt in PROMPTS:
        body = {"model": model, "prompt": prompt, "stream": False, "options": res["options"]}
        if think_capable:
            body["think"] = "low" if "gpt-oss" in model else False
        t0 = time.time()
        try:
            r = post("/api/generate", body)
        except Exception as e:
            res["runs"].append({"name": name, "error": str(e)})
            continue
        wall = time.time() - t0
        text = THINK.sub("", r.get("response", "")).strip()
        ev, ed = r.get("eval_count", 0), r.get("eval_duration", 1) / 1e9
        pc, pd = r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 1) / 1e9
        thai = len(THAI.findall(text))
        run_ = {"name": name, "wall_s": round(wall, 2), "gen_tokens": ev, "gen_s": round(ed, 2),
                "gen_tok_s": round(ev / ed, 1) if ed else None,
                "prompt_tokens": pc, "prefill_tok_s": round(pc / pd, 1) if pd else None,
                "thai_chars": thai, "thai_chars_per_s": round(thai / wall, 1) if wall else None,
                "thinking_chars": len(r.get("thinking", "") or ""),
                "cjk_chars": len(CJK.findall(text)), "other_script_chars": len(OTHER_SCRIPT.findall(text)),
                "done_reason": r.get("done_reason"), "checks": checks(name, text), "output": text}
        res["runs"].append(run_)
        print(f"{model:45s} {name:12s} gen {run_['gen_tok_s']} tok/s  thai {run_['thai_chars_per_s']} ch/s  wall {run_['wall_s']}s", flush=True)
    res["ollama_ps_after"] = sh("ollama ps")
    res["mem_free_after"] = mem_free_pct()
    ok = [r for r in res["runs"] if "gen_tok_s" in r]
    med = lambda xs: round(statistics.median(xs), 2) if xs else None
    res["summary"] = {
        "median_gen_tok_s": med([r["gen_tok_s"] for r in ok]),
        "median_prefill_tok_s": med([r["prefill_tok_s"] for r in ok]),
        "median_thai_chars_per_s": med([r["thai_chars_per_s"] for r in ok if r["thai_chars"] > 20]),
        "tokens_per_thai_char": round(sum(r["gen_tokens"] for r in ok) / max(1, sum(r["thai_chars"] for r in ok)), 2),
        "cjk_leak_runs": sum(1 for r in ok if r["cjk_chars"] or r["other_script_chars"]),
        "math_correct": next((r["checks"].get("correct") for r in ok if r["name"] == "math"), None),
        "culture_correct": next((r["checks"].get("correct") for r in ok if r["name"] == "thai_culture"), None),
    }
    sh(f"ollama stop {model}")
    with open(os.path.join(OUT, slug + ".json"), "w") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("SUMMARY", model, json.dumps(res["summary"], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    for m in sys.argv[1:]:
        run(m)
