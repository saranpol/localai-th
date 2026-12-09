#!/usr/bin/env python3
"""Measure whole-machine wall power (mW, from macOS battery telemetry SystemPowerIn, no sudo)
while idle and while an Ollama model generates a long Thai answer.
Usage: python3 power.py <model> [...]  -> results/power_<slug>.json
Caveat: whole MacBook (screen on, other apps running), so we report idle, during, and the delta."""
import json, os, re, statistics, subprocess, sys, threading, time, urllib.request

HOST = "http://127.0.0.1:11434"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
PROMPT = "เขียนเรียงความภาษาไทยเรื่อง 'ข้อดีและข้อเสียของการใช้ปัญญาประดิษฐ์ในชีวิตประจำวัน' ยาวประมาณ 6 ย่อหน้า"


def watts():
    o = subprocess.run(["ioreg", "-rw0", "-c", "AppleSmartBattery"], capture_output=True, text=True).stdout
    m = re.search(r'"SystemPowerIn"=(\d+)', o)
    return int(m.group(1)) / 1000 if m else None


def sample(seconds):
    xs, t_end = [], time.time() + seconds
    while time.time() < t_end:
        w = watts()
        if w: xs.append(w)
        time.sleep(0.5)
    return xs


def run(model):
    subprocess.run("ollama stop $(ollama ps | awk 'NR>1{print $1}') 2>/dev/null", shell=True)
    time.sleep(5)
    idle = sample(15)
    body = {"model": model, "prompt": PROMPT, "stream": False, "options": {"temperature": 0, "seed": 42, "num_predict": 900}}
    if any(k in model for k in ("qwen3", "deepseek-r1", "typhoon2.5", "gemma4")):
        body["think"] = False
    # load first so we measure generation, not disk reads
    urllib.request.urlopen(urllib.request.Request(HOST + "/api/generate", json.dumps({"model": model, "prompt": "hi", "stream": False, "options": {"num_predict": 1}}).encode(), {"Content-Type": "application/json"}), timeout=600).read()
    during, stop = [], threading.Event()
    def loop():
        while not stop.is_set():
            w = watts()
            if w: during.append(w)
            time.sleep(0.5)
    th = threading.Thread(target=loop); th.start()
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(HOST + "/api/generate", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=900).read())
    wall = time.time() - t0
    stop.set(); th.join()
    res = {"model": model, "at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "idle_w_median": round(statistics.median(idle), 1), "during_w_median": round(statistics.median(during), 1),
           "during_w_max": round(max(during), 1), "samples_idle": len(idle), "samples_during": len(during),
           "gen_tokens": r.get("eval_count"), "gen_s": round(r.get("eval_duration", 0) / 1e9, 1), "wall_s": round(wall, 1)}
    res["delta_w"] = round(res["during_w_median"] - res["idle_w_median"], 1)
    res["wh_per_1000_tokens"] = round(res["during_w_median"] * (res["gen_s"] / 3600) / max(1, res["gen_tokens"]) * 1000, 3)
    subprocess.run(["ollama", "stop", model])
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", model)
    json.dump(res, open(os.path.join(OUT, f"power_{slug}.json"), "w"), indent=1)
    print("POWER", json.dumps(res), flush=True)


if __name__ == "__main__":
    for m in sys.argv[1:]:
        run(m)
