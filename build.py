#!/usr/bin/env python3
"""Build the static Thai site into docs/ from data/products.json + bench/results/*.json (+ data/grades.json)."""
import glob, html, json, os, re, shutil
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
SITE = "https://localai.fa.fan"
P = json.load(open(os.path.join(ROOT, "data/products.json")))
GRADES = json.load(open(os.path.join(ROOT, "data/grades.json"))) if os.path.exists(os.path.join(ROOT, "data/grades.json")) else {}
CITED = json.load(open(os.path.join(ROOT, "data/cited.json")))
FX, VAT = P["fx_usd_thb"], P["vat"]
for s in P["subscriptions"]:
    s["thb"] = s.get("thb") or round(s["usd"] * FX * (1 + VAT))
SUB = {s["id"]: s for s in P["subscriptions"]}
PROD = {p["id"]: p for p in P["products"]}
e = html.escape

# ---------- benchmark data ----------
NICE = {
    "hf.co/typhoon-ai/typhoon2.5-qwen3-4b-gguf:Q4_K_M": "Typhoon 2.5 4B (ไฟล์ HF)",
    "llama3.2:3b": "Llama 3.2 3B", "gemma4:e4b": "Gemma 4 E4B", "qwen3.5:4b": "Qwen 3.5 4B",
    "qwen3:8b": "Qwen3 8B", "llama3.1:8b": "Llama 3.1 8B", "scb10x/llama3.1-typhoon2-8b-instruct": "Typhoon 2 8B",
    "qwen3.5:9b": "Qwen 3.5 9B", "deepseek-r1:8b": "DeepSeek-R1 8B", "gemma4:12b": "Gemma 4 12B",
    "qwen3:14b": "Qwen3 14B", "gpt-oss:20b": "gpt-oss 20B",
    "scb10x/typhoon2.5-qwen3-4b": "Typhoon 2.5 4B (ทางการ)", "scb10x/typhoon2.1-gemma3-12b": "Typhoon 2.1 12B", "iapp/chinda-qwen3-4b": "Chinda 4B (iApp)",
}
B = {}
for f in glob.glob(os.path.join(ROOT, "bench/results/*.json")):
    if os.path.basename(f).startswith("power_"):
        continue
    d = json.load(open(f))
    m = d["model"]
    ps = d.get("ollama_ps", "").splitlines()
    row = ps[-1].split() if len(ps) > 1 else []
    size = proc = runner = ""
    mm = re.search(r"(\d+(?:\.\d+)?) GB\s+(.+?)\s{2,}(\d+)\s+(\w+)", d.get("ollama_ps", ""))
    if mm:
        size, proc, runner = mm.group(1), mm.group(2).strip(), mm.group(4)
    runs = [r for r in d["runs"] if "gen_tok_s" in r]
    B[m] = dict(name=NICE.get(m, m), tag=m, s=d["summary"], ram=size, proc=proc, runner=runner,
                load=d.get("cold_load_s"), runs={r["name"]: r for r in runs}, when=d["started"])
POWER = {}
for f in glob.glob(os.path.join(ROOT, "bench/results/power_*.json")):
    d = json.load(open(f)); POWER[d["model"]] = d
ORDER = sorted(B, key=lambda m: float(B[m]["ram"] or 99))


def grade(m):
    g = GRADES.get(m)
    return g["score"] if g else None


def thb(n):
    return "฿{:,.0f}".format(n)


# ---------- layout ----------
NAV = [("/", "เริ่มที่นี่"), ("/benchmark/", "ผลวัดจริง"), ("/thai-models/", "โมเดลภาษาไทย"),
       ("/calculator/", "คำนวณความคุ้ม"), ("/budget/", "ซื้ออะไรดีตามงบ"), ("/gpu/", "การ์ดจอสำหรับ AI"), ("/mac-vs-pc/", "Mac หรือการ์ดจอ"),
       ("/install-ollama/", "ติดตั้ง Ollama"), ("/install-lm-studio/", "ติดตั้ง LM Studio"), ("/faq/", "คำถามที่พบบ่อย")]
DISC = ("ลิงก์ซื้อสินค้าในเว็บนี้เป็นลิงก์พันธมิตร (affiliate) ของร้านค้าออนไลน์ ถ้าคุณซื้อผ่านลิงก์ เราได้ค่าคอมมิชชันราว 2% "
        "(สูงสุด ฿225 ต่อคำสั่งซื้อ) ราคาที่คุณจ่ายเท่าเดิม เราไม่รับเงินจากแบรนด์ ตัวเลขที่เราวัดเองทำบน MacBook Pro M2 Pro ของเรา ตัวเลขของเครื่องอื่นมาจากแหล่งที่ลิงก์ไว้")


def page(path, title, desc, body, jsonld=None, scripts=""):
    canon = SITE + path
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == path else ""}>{e(t)}</a>' for h, t in NAV)
    ld = ""
    graph = [{"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "รัน AI เอง", "inLanguage": "th"},
             {"@type": "WebPage", "@id": canon + "#page", "url": canon, "name": title, "description": desc,
              "isPartOf": {"@id": SITE + "/#website"}, "inLanguage": "th", "dateModified": P["checked"]}]
    if jsonld:
        graph += jsonld
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"
    doc = f"""<!doctype html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="article"><meta property="og:locale" content="th_TH"><meta property="og:site_name" content="รัน AI เอง">
<meta property="og:image" content="{SITE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}/og.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;600;700&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css?v={VER}">{ld}</head>
<body><header class="top"><div class="wrap"><a class="logo" href="/">รัน <b>AI</b> เอง</a><nav aria-label="เมนู">{nav}</nav></div></header>
<main><div class="wrap">{body}</div></main>
<footer><div class="wrap"><p>{e(DISC)}</p><p>ราคาสินค้าอัปเดตล่าสุด {thai_date(P['checked'])} · <a href="/about/">วิธีวัดและเกี่ยวกับเรา</a></p></div></footer>
{scripts}</body></html>"""
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(doc)
    PAGES.append(path)


TH_M = ["", "ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]


def thai_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d} {TH_M[m]} {y + 543}"


def buy(pid, note=""):
    p = PROD[pid]
    meta = p["shop"] + (f" · {p['variant']}" if p.get("variant") else "")
    oos = f'<div class="meta"><b>{e(p["stock_note"])}</b></div>' if p.get("stock_note") else ""
    return (f'<div class="buy"><div><div class="nm">{e(p["name"])}</div><div class="meta">{e(meta)}</div>'
            f'<div class="meta">{e(note or p["why"])}</div>{oos}</div><div class="pr">{thb(p["price"])}</div>'
            f'<a class="btn" href="{p["aff"]}" rel="sponsored nofollow noopener" target="_blank">ดูราคาล่าสุดที่ร้าน</a></div>')


def tbl(head, rows, num=()):
    h = "".join(f'<th{" class=n" if i in num else ""}>{x}</th>' for i, x in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td{" class=n" if i in num else ""}>{x}</td>' for i, x in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="tscroll"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def yes(v):
    if v is None:
        return '<span class="small">หมดเวลา</span>'
    if v == "fix":
        return '<span class="small">ผิดก่อน แล้วแก้เองจนถูก</span>'
    return '<span class="ok">ถูก</span>' if v else '<span class="no">ผิด</span>'


QUANT = json.load(open(os.path.join(ROOT, "data/quant.json"))) if os.path.exists(os.path.join(ROOT, "data/quant.json")) else {}
ENGINE = {"mlx": "MLX", "llamacpp": "llama.cpp", "llama": "llama.cpp", "ollama": "llama.cpp"}


def bench_table():
    rows = []
    for m in ORDER:
        b = B[m]; s = b["s"]; g = grade(m); q = QUANT.get(m, {})
        eng = ENGINE.get(b["runner"].lower(), b["runner"] or "llama.cpp")
        rows.append([f'<b>{e(b["name"])}</b><br><code>{e(b["tag"])}</code>', e(q.get("params") or "–"), e(f'{eng} · {q.get("quant") or "?"}'),
                     b["ram"] + " GB", e(b["proc"]),
                     s["median_gen_tok_s"], s["median_thai_chars_per_s"], s["tokens_per_thai_char"],
                     yes(s["math_correct"]), yes(s["culture_correct"]), (f"{g}/10" if g is not None else "–"), b["load"]])
    return tbl(["โมเดล", "พารามิเตอร์", "เอนจิน · รูปแบบไฟล์", "ใช้หน่วยความจำ", "รันบน", "โทเคน/วินาที", "ตัวอักษรไทย/วินาที", "โทเคนต่อตัวอักษรไทย",
                "โจทย์เลข", "ลอยกระทง", "คะแนนภาษาไทย", "โหลดครั้งแรก (วินาที)"], rows, num=(3, 5, 6, 7, 11))


def best(key, pool=None, hi=True):
    pool = pool or list(B)
    return sorted(pool, key=lambda m: (B[m]["s"].get(key) or 0), reverse=hi)[0]


import importlib.util
_sp = importlib.util.spec_from_file_location("benchmod", os.path.join(ROOT, "bench/bench.py"))
_bm = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_bm)
BENCH_PROMPTS = _bm.PROMPTS


def _opt(name, kind="json"):
    f = os.path.join(ROOT, "data", name)
    if not os.path.exists(f):
        return None
    return json.load(open(f)) if kind == "json" else open(f).read().strip()


CALIB = _opt("calib.json")
MLX_CMP = _opt("mlx.json")
OLLAMA_DEMO = _opt("ollama_demo.txt", "txt") or "(กำลังเก็บผล)"

exec(open(os.path.join(ROOT, "pages.py")).read())

if __name__ == "__main__":
    VER = date.today().strftime("%Y%m%d")
    PAGES = []
    if os.path.exists(OUT):
        for x in os.listdir(OUT):
            if x not in ("CNAME", ".nojekyll") and not x.startswith("google"):
                p = os.path.join(OUT, x)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    for f in ("style.css", "calc.js", "replay.js", "og.jpg", "favicon.svg", "164213a895118ad8fd2870fe2f670b64.txt", "BingSiteAuth.xml"):
        shutil.copy(os.path.join(ROOT, "site", f), OUT)
    build_all()
    urls = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{P['checked']}</lastmod></url>" for p in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    shutil.copy(os.path.join(ROOT, "data/products.json"), os.path.join(OUT, "prices.json"))
    print("built", len(PAGES), "pages")
