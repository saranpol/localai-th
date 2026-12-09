# Page content. Executed inside build.py (shares its globals: B, P, PROD, SUB, CITED, POWER, page(), buy(), tbl() ...).

PLUS = SUB["chatgpt-plus"]["thb"]


def S(m, k):
    return B[m]["s"].get(k) if m in B else None


def mac_power():
    """Watts for a Mac while the model works. We have no clean own reading (see benchmark page), so use
    Apple's published maximum for Mac mini M6 as the worst case."""
    return CITED["macpower"]["rows"]["mac-m6-16"]["max"]


def power_table():
    r = CITED["macpower"]["rows"]
    rows = [[e(r[k]["label"]), r[k]["idle"], r[k]["max"]] for k in ("mac-m6-16", "mac-m5pro-24")]
    rows += [[e(PROD[k]["name"]) + " (เฉพาะการ์ด)", "–", w] for k, w in CITED["tgp"]["rows"].items()]
    return tbl(["เครื่อง", "ตอนว่าง (วัตต์)", "สูงสุด (วัตต์)"], rows, num=(1, 2))


def subs_table():
    rows = [[e(s["name"]), thb(s["thb"]), e(s["note"])] for s in P["subscriptions"]]
    return tbl(["บริการ", "ต่อเดือน (บาท)", "ที่มา"], rows, num=(1,))


def replay_data():
    want = []
    for m in ["gemma4:e4b", "gemma4:12b", "qwen3:14b"]:
        if m and m in B and m not in want:
            want.append(m)
    out = []
    for m in want:
        r = B[m]["runs"].get("explain")
        if not r:
            continue
        first = max(0.2, round(r["wall_s"] - r["gen_s"], 1))
        out.append({"label": B[m]["name"] + f" ({B[m]['ram']} GB)", "text": re.sub(r"\*\*|^#+ ", "", r["output"], flags=re.M), "genS": r["gen_s"],
                    "first": first, "cps": r["thai_chars_per_s"], "tps": r["gen_tok_s"]})
    return out


def top_thai(max_ram):
    pool = [m for m in B if float(B[m]["ram"] or 99) <= max_ram and "100% GPU" in B[m]["proc"]]
    if not pool:
        return None
    return sorted(pool, key=lambda m: ((grade(m) or 0), S(m, "median_thai_chars_per_s") or 0), reverse=True)[0]


def big_line(mid, big):
    if big and big != mid:
        return mtag(big)
    return (f"{mtag(mid)} ตัวเดียวกันนี้ยังดีที่สุดในการทดสอบของเรา เครื่องแรมมากรันได้สบายพร้อมเปิดโปรแกรมอื่น "
            "ตัวที่ใหญ่กว่า เช่น <code>gemma4:26b</code> หรือ <code>qwen3.6:27b</code> เราไม่ได้วัดเพราะเครื่องเรามีแรม 16GB") if mid else '–'


def gptoss_line():
    if 'gpt-oss:20b' not in B:
        return ''
    b = B['gpt-oss:20b']
    return (f"gpt-oss 20B ใช้หน่วยความจำ {b['ram']}GB เกินที่ Mac 16GB ให้ GPU ใช้ได้ จึงล้นไปซีพียู ({b['proc']}) "
            f"โหลดครั้งแรก {b['load']:.0f} วินาที ตอบได้แค่ราว {b['s']['median_gen_tok_s']} โทเคนต่อวินาที และ 3 ใน 6 ข้อตอบไม่เสร็จใน 15 นาที "
            f"ตัวเลขช้ากว่าที่ควรมาก (โมเดลนี้ใช้งานจริงแค่ราว 3.6B ต่อคำ) สาเหตุน่าจะเป็นหน่วยความจำไม่พอจนเครื่องต้องสลับข้อมูลลงดิสก์ระหว่างที่โปรแกรมอื่นเปิดอยู่ "
            f"เครื่อง 16GB ที่ปิดโปรแกรมอื่นอาจรันได้ดีกว่านี้ แต่เรายังไม่ได้ลอง ถ้าจะใช้ตัวนี้เป็นหลัก เครื่อง 24GB ขึ้นไปปลอดภัยกว่า คะแนนภาษาไทยของมันต่ำส่วนหนึ่งเพราะหมดเวลา 3 ข้อบนเครื่องเรา ไม่ได้สะท้อนฝีมือภาษาไทยทั้งหมด")


def simple_table():
    rows = []
    for m in sorted(B, key=lambda m: -(grade(m) or 0)):
        b = B[m]; s = b["s"]; fits = "100% GPU" in b["proc"]
        speed = s["median_thai_chars_per_s"] if fits else "ช้ามาก (แรมไม่พอ)"
        rows.append([f'<b>{e(b["name"])}</b>', (f"{grade(m)}/10" if grade(m) is not None else "–"), speed, b["ram"] + " GB"])
    return tbl(["โมเดล", "คะแนนภาษาไทย", "พิมพ์ภาษาไทยได้ (ตัวอักษร/วินาที)", "กินหน่วยความจำ"], rows, num=(1, 2, 3))


GLOSSARY = """<details class="gloss" open><summary>ศัพท์ 5 คำที่เจอในเว็บนี้</summary><dl>
<dt>โมเดล</dt><dd>ตัว AI ที่โหลดมาไว้ในเครื่อง ตัวเลขท้ายชื่อ เช่น 4B, 12B คือขนาด (พันล้านพารามิเตอร์) ยิ่งใหญ่ยิ่งเก่งแต่กินหน่วยความจำและช้าลง</dd>
<dt>Ollama / LM Studio</dt><dd>โปรแกรมฟรีสำหรับโหลดและคุยกับโมเดลในเครื่อง</dd>
<dt>หน่วยความจำ (แรม, VRAM)</dt><dd>โมเดลต้องลงหน่วยความจำได้ทั้งก้อนถึงจะเร็ว บน Mac คือแรมของเครื่อง บนพีซีคือแรมของการ์ดจอ (VRAM)</dd>
<dt>โทเคน</dt><dd>หน่วยย่อยที่โมเดลใช้อ่านและเขียน ภาษาไทยแต่ละโมเดลหั่นไม่เท่ากัน เราจึงวัดเป็น “ตัวอักษรไทยต่อวินาที” ซึ่งตรงกับที่คุณเห็นบนจอ</dd>
<dt>Q4, GGUF, MLX</dt><dd>รูปแบบไฟล์โมเดล Q4 คือบีบให้เล็กลงราว 4 เท่าโดยเสียคุณภาพนิดเดียว GGUF ใช้ได้ทุกเครื่อง MLX เป็นแบบเฉพาะ Mac</dd>
</dl></details>"""


def typhoon_line():
    t = [m for m in ("scb10x/typhoon2.1-gemma3-12b", "scb10x/typhoon2.5-qwen3-4b", "scb10x/llama3.1-typhoon2-8b-instruct", "iapp/chinda-qwen3-4b") if m in B]
    parts = ", ".join(f"{B[m]['name']} {grade(m)}/10" for m in t if grade(m) is not None)
    return ("<li>โมเดลที่ทีมไทยปรับมาให้เก่งภาษาไทย (Typhoon ของ SCB 10X และ Chinda ของ iApp) เราใช้ไฟล์ทางการจากคลังของ Ollama ได้คะแนน " + parts +
            " ข้อควรรู้: Typhoon 2.1 คิดเป็นภาษาอังกฤษก่อนตอบโดยค่าเริ่มต้น เราสั่งปิดด้วย think=false แบบเดียวกับตัวอื่น ส่วน Chinda ยังมีส่วนคิด (&lt;think&gt;) หลุดมาในโจทย์เลข "
            "รอบแรกเราทดสอบ Typhoon 2.5 จากไฟล์บน Hugging Face ซึ่งอาจตั้งรูปแบบแชทผิด จึงตัดผลนั้นออกและวัดใหม่ด้วยไฟล์ทางการ (ผลเก่าเก็บไว้ใน GitHub) OpenThaiGPT เรายังไม่ได้ทดสอบ</li>")


def mtag(m):
    return f'<b>{e(B[m]["name"])}</b> (<code>{e(B[m]["tag"])}</code>)'


def build_all():
    pw = mac_power()
    small, mid, big = top_thai(5), top_thai(9.5), top_thai(12)
    faq = []

    # ---------------- index ----------------
    body = f"""
<p class="stamp">วัดจริงบนเครื่องเรา · อัปเดต {thai_date(P['checked'])}</p>
<h1>รัน AI ในเครื่องตัวเอง คุ้มกว่าจ่ายรายเดือนไหม</h1>
<p class="lede read">เราลง AI แบบดาวน์โหลดฟรี {len(B)} ตัวไว้ในโน้ตบุ๊ก (MacBook Pro แรม 16GB) ให้ทุกตัวตอบคำถามภาษาไทยชุดเดียวกัน จับเวลาทุกคำตอบ แล้วเอาราคาฮาร์ดแวร์วันนี้มาหารเทียบกับค่า ChatGPT Plus ({thb(PLUS)}/เดือน)</p>
<h2>คำตอบสั้น</h2>
<div class="verdict warn"><p><b>ไม่คุ้ม ถ้าจะซื้อเครื่องใหม่มาแทน ChatGPT/Claude/Gemini</b> Mac mini M6 แรม 24GB ราคา {thb(PROD['mac-m6-24']['price'])} เท่ากับค่า ChatGPT Plus ราว {PROD['mac-m6-24']['price'] / PLUS:.0f} เดือน และโมเดลที่รันในเครื่องได้ยังตอบภาษาไทยเก่งสู้บริการรายเดือนไม่ได้</p></div>
<div class="verdict"><p><b>คุ้ม ถ้ามีเครื่องอยู่แล้ว</b> Mac ชิป M แรม 16GB หรือพีซีที่มีการ์ดจอ VRAM 8GB ขึ้นไป ลองได้ฟรีวันนี้ ค่าไฟเพิ่มแค่หลักสิบบาทต่อเดือน{f' (Mac mini M6 ใช้ไฟสูงสุด {pw} วัตต์ตามสเปกของ Apple)'}</p>
<p><b>คุ้ม ถ้าข้อมูลออกนอกเครื่องไม่ได้</b> เอกสารลูกค้า สัญญา ข้อมูลคนไข้ หรือใช้งานที่ไม่มีเน็ต</p>
<p><b>คุ้ม ถ้าใช้หนักแบบอัตโนมัติ</b> เช่นสรุปเอกสารหลายพันชิ้นต่อวันผ่านสคริปต์ ซึ่งถ้าใช้ API จะเสียเงินตามจำนวนโทเคน</p></div>

<h2>ดูความเร็วจริง</h2>
<section class="replay" aria-label="ดูความเร็วจริง">
<p class="q">คำถาม: “อธิบายให้นักเรียน ม.2 เข้าใจว่าทำไมท้องฟ้าถึงเป็นสีฟ้า ไม่เกิน 4 ประโยค” · กดเลือกโมเดลเพื่อดูคำตอบจริงที่ความเร็วที่เราวัดได้</p>
<div class="bar"></div><div class="out" aria-live="off"></div><div class="meter"></div>
</section>
<p class="small">ข้อความด้านบนคือคำตอบจริงจากการทดสอบ เล่นซ้ำตามเวลาที่วัดได้บนเครื่องเรา ไม่ได้แต่งเพิ่ม</p>

<h2>ตัวเลขสำคัญจากการวัด</h2>
{GLOSSARY}
{simple_table()}
<p class="small">เรียงตามคะแนนภาษาไทย ความเร็วคือจำนวนตัวอักษรไทยที่ขึ้นบนจอต่อวินาที (คนอ่านภาษาไทยได้ราว 10–20 ตัวอักษรต่อวินาที ตัวไหนเกินนั้นก็ถือว่าทันอ่าน) ตารางเต็มพร้อมโทเคน/วินาที โจทย์เลข และคำตอบดิบ อยู่ที่ <a href="/benchmark/">หน้าผลวัดจริง</a></p>

<h2>เลือกอ่านตามสิ่งที่อยากรู้</h2>
<ul>
<li><a href="/calculator/">คำนวณว่าเครื่องที่อยากซื้อ คืนทุนกี่เดือน</a> ใส่ราคา ค่าไฟ ชั่วโมงใช้งานของคุณเอง</li>
<li><a href="/budget/">ซื้ออะไรดีตามงบ ฿0 / ~฿10,000 / ~฿20,000 / ~฿40,000 / ~฿60,000</a> พร้อมราคาวันนี้</li>
<li><a href="/thai-models/">โมเดลไหนพูดไทยรู้เรื่อง</a> และตัวไหนควรเลี่ยง</li>
<li><a href="/mac-vs-pc/">Mac หรือการ์ดจอ NVIDIA</a></li>
<li><a href="/install-ollama/">ติดตั้ง Ollama ทีละขั้น</a> · <a href="/install-lm-studio/">ติดตั้ง LM Studio</a></li>
</ul>
"""
    page("/", "รัน AI ในเครื่องตัวเอง คุ้มไหม? ผลวัดจริงบน Mac 16GB + ราคาฮาร์ดแวร์วันนี้",
         f"เราวัดโมเดลเปิด {len(B)} ตัวกับคำถามภาษาไทยชุดเดียวกันบน Mac แรม 16GB ทั้งความเร็ว ตัวอักษรไทยต่อวินาที คะแนนภาษาไทย และเทียบค่าเครื่องกับ ChatGPT Plus", body,
         scripts=f"<script>window.REPLAY={json.dumps(replay_data(), ensure_ascii=False)}</script><script src='/replay.js?v={VER}' defer></script>")

    # ---------------- benchmark ----------------
    prompts = "".join(f"<li><b>{e(n)}</b>: {e(p if len(p) < 160 else p[:160] + '…')}</li>" for n, p in BENCH_PROMPTS)
    raw = ""
    for m in ORDER:
        b = B[m]
        inner = "".join(f"<h3>{e(k)} · {r['gen_tok_s']} โทเคน/วินาที · {r['thai_chars_per_s']} ตัวอักษรไทย/วินาที</h3><pre>{e(r['output'])}</pre>" for k, r in b["runs"].items())
        g = GRADES.get(m)
        note = f"<p><b>ผู้ตรวจให้ {g['score']}/10:</b> {e(g['note'])}</p>" if g else ""
        raw += f"<details><summary>{e(b['name'])} ({e(b['tag'])})</summary>{note}{inner}</details>"
    a, n = CITED["apple"], CITED["nvidia"]
    apple_rows = [[e(r[0]), r[1], r[2]] for r in a["rows"]]
    nv_rows = [[e(r[0]), r[1], r[2]] for r in n["rows"]]
    calib = CALIB if CALIB else None
    calib_txt = (f"<p>เพื่อเช็กว่าเครื่องเราไม่ได้เร็วหรือช้าผิดปกติ เรารันการทดสอบมาตรฐานเดียวกับตาราง (LLaMA 2 7B Q4_0, llama-bench) ด้วย llama.cpp {e(calib['ver'])} ได้ <b>{calib['tg']} โทเคน/วินาที</b> "
                 f"เทียบกับ {a['rows'][0][2]} ในตาราง ตัวเลขของเราสูงกว่าเล็กน้อยเพราะ llama.cpp รุ่นใหม่เร็วขึ้น แปลว่าใช้ตารางด้านบนประมาณความเร็วเครื่องอื่นได้</p>") if calib else ""
    body = f"""
<p class="stamp">ทดสอบเมื่อ {thai_date(P['checked'])}</p>
<h1>ผลวัดจริง: โมเดล AI {len(B)} ตัว บน Mac M2 Pro แรม 16GB ตอบภาษาไทย</h1>
<p class="lede read">ทุกตัวเลขในหน้านี้วัดบนเครื่องเราเอง ยกเว้นตารางที่เขียนว่า “อ้างอิง” ซึ่งมีลิงก์ที่มากำกับ</p>
<h2>เครื่องและวิธีวัด</h2>
<ul>
<li>เครื่อง: MacBook Pro 14 นิ้ว ชิป Apple M2 Pro (CPU 12 คอร์, GPU 19 คอร์) แรม 16GB, macOS 26.6, เสียบสายชาร์จ</li>
<li>โปรแกรม: Ollama 0.40.21 ตั้งค่าเริ่มต้น (context 4,096) ทุกโมเดลเป็นไฟล์มาตรฐานที่ Ollama ให้มา (Q4_K_M สำหรับ llama.cpp, nvfp4 สำหรับ MLX, MXFP4 สำหรับ gpt-oss ดูคอลัมน์รูปแบบไฟล์)</li>
<li>ปิดโหมดคิดก่อนตอบ (thinking) ในทุกโมเดลที่ปิดได้ เพื่อให้เทียบกันที่คำตอบ ตั้ง temperature 0 และ seed 42 ให้ผลซ้ำได้ ตอบได้ยาวสุด 700 โทเคน</li>
<li>คำถามภาษาไทย 6 ข้อเหมือนกันทุกโมเดล:<ul>{prompts}</ul></li>
<li>ความเร็วเป็นค่ากลาง (median) ของ 6 คำถาม (จำนวนคู่ จึงเป็นค่าเฉลี่ยของสองตัวกลาง) “ตัวอักษรไทย/วินาที” นับเฉพาะตัวอักษรไทยในคำตอบ หารด้วยเวลาทั้งหมดจากกดส่งถึงได้คำตอบครบ</li>
<li>หน่วยความจำที่ใช้และ “รันบน” อ่านจากคำสั่ง <code>ollama ps</code> ระหว่างทดสอบ (“100% GPU” แปลว่าโมเดลอยู่บน GPU ทั้งก้อน)</li>
<li>โจทย์เลข: คำตอบที่ถูกคือ 2,000 บาท เราอ่านคำตอบสุดท้ายของทุกโมเดลทีละข้อ ถ้าเปิดด้วยตัวเลขผิดแล้วแก้เองจนถูก ตารางจะเขียนว่า “ผิดก่อน แล้วแก้เองจนถูก” ถ้าวนไปมาไม่ฟันธงถือว่าผิด ข้อลอยกระทงถูกเมื่อบอกว่าเป็นวันเพ็ญ (ขึ้น 15 ค่ำ) เดือน 12</li>
<li>คะแนนภาษาไทย 0–10: ผู้ตรวจคือ Claude (AI ของ Anthropic ซึ่งไม่ได้อยู่ในรายการที่ทดสอบ) ตรวจ 2 รอบแยกกัน แต่ละรอบเห็นคำตอบทั้ง {len(B)} ชุดพร้อมกันโดยเปลี่ยนชื่อโมเดลเป็นตัวอักษรสุ่ม ให้คะแนนจาก ความถูกต้องของเนื้อหา ภาษาไทยเป็นธรรมชาติไหม และทำตามคำสั่งไหม (ความยาว รูปแบบ) คะแนนในตารางคือค่าเฉลี่ยของสองรอบ ไม่ใช่ความเห็นของคน ถ้าอยากตรวจเอง คำตอบดิบอยู่ท้ายหน้านี้</li>
<li>DeepSeek-R1 ยังคิดก่อนตอบ (ข้อความในแท็ก &lt;think&gt;) แม้เราสั่งปิดแล้ว คำตอบดิบของมันจึงมีส่วนคิดติดมาด้วย เราไม่ตัดออก</li>
<li>เครื่องเปิดโปรแกรมอื่นทำงานไปพร้อมกัน ตัวเลขจึงเป็นการใช้งานจริงแบบคนทั่วไป ไม่ใช่ห้องแล็บปิด</li>
</ul>
<h2>ผลทั้งหมด</h2>
{bench_table()}
<p class="small">อ่านตารางนี้ให้ถูก: (1) Ollama เลือกเอนจินเองตามโมเดล Gemma 4 และ Qwen 3.5 รันด้วย MLX ของ Apple ด้วยไฟล์แบบ nvfp4 ส่วนตัวอื่นรันด้วย llama.cpp ด้วยไฟล์ Q4_K_M ความเร็วที่ต่างกันจึงมาจากทั้งตัวโมเดลและเอนจิน ไม่ใช่โมเดลอย่างเดียว เราวัดตามที่ผู้ใช้ทั่วไปจะได้จากคำสั่ง <code>ollama run</code> (2) แต่ละคอลัมน์ความเร็วเป็นค่ากลางของตัวเอง โทเคน/วินาทีนับเฉพาะช่วงพิมพ์คำตอบ ส่วนตัวอักษรไทย/วินาทีนับเวลาทั้งหมดรวมช่วงอ่านคำถาม และไม่นับข้อที่คำตอบมีตัวอักษรไทยน้อยกว่า 20 ตัว (เช่นตอนที่โมเดลตอบเป็นภาษาอังกฤษ) ตัวเลขสองคอลัมน์จึงหารกันไม่ลงตัวพอดี (3) Gemma 4 E4B ชื่อบอก 4B แต่ <code>ollama show</code> รายงานพารามิเตอร์รวม 8.1B (“E” ย่อจาก effective แบบเดียวกับ Gemma 3n ส่วนเกินเป็นตาราง embedding ต่อชั้น) ไฟล์จึงใหญ่กว่าที่ชื่อบอก (4) ทุกตัวเลขมาจากการรันครั้งเดียวต่อคำถาม ไม่ได้รันซ้ำหาค่าความแปรปรวน</p>
<h2>ทำไมเราดู “ตัวอักษรไทยต่อวินาที” แทน “โทเคนต่อวินาที”</h2>
<p>โมเดลอ่านและเขียนเป็นหน่วยย่อยเรียกว่าโทเคน ภาษาอังกฤษหนึ่งคำมักเป็นหนึ่งโทเคน แต่ภาษาไทยแต่ละโมเดลหั่นไม่เท่ากัน ในการวัดของเรา {', '.join(f"{B[m]['name']} ใช้ {S(m,'tokens_per_thai_char')} โทเคนต่อตัวอักษร" for m in sorted(B, key=lambda m: S(m,'tokens_per_thai_char'))[:2])} ขณะที่ {', '.join(f"{B[m]['name']} ใช้ {S(m,'tokens_per_thai_char')}" for m in sorted(B, key=lambda m: -S(m,'tokens_per_thai_char'))[:2])}</p>
<p>ผลคือโมเดลที่ตัวเลขโทเคนต่อวินาทีสูงกว่า อาจพิมพ์ภาษาไทยออกมาช้ากว่าบนจอจริง ถ้าคุณใช้ภาษาไทยเป็นหลัก ให้ดูคอลัมน์ตัวอักษรไทยต่อวินาที</p>
<h2>ไฟที่เครื่องกิน</h2>
<p>ข้อนี้เรายังไม่มีตัวเลขที่วัดเองได้อย่างสะอาด เซนเซอร์ไฟของ MacBook อ่านได้ก็จริง แต่ช่วงที่วัด เครื่องกำลังชาร์จแบตและมีงานอื่นรันอยู่ ตัวเลขจึงปนกันจนใช้ไม่ได้ เราเลยไม่เอามาลง และใช้สเปกที่ผู้ผลิตประกาศแทน</p>
{power_table()}
<p class="small">ที่มา: <a href="{CITED['macpower']['src']}" rel="nofollow noopener">Apple: Mac mini power consumption</a> ({e(CITED['macpower']['note'])}) · <a href="{CITED['tgp']['src']}" rel="nofollow noopener">NVIDIA: สเปกกำลังไฟการ์ด</a></p>
<p>ตัวอย่างกรณีกินไฟมาก: Mac mini M6 ทำงานเต็มที่ {pw} วัตต์ วันละ 2 ชั่วโมงทุกวัน คือ {pw * 2 * 30 / 1000:.1f} หน่วยต่อเดือน คิดค่าไฟเฉลี่ย {P['electricity_thb_per_kwh']} บาทต่อหน่วย ({e(P['electricity_note'])}) เท่ากับราว {pw * 2 * 30 / 1000 * P['electricity_thb_per_kwh']:.0f} บาทต่อเดือน ส่วนพีซีที่มี RTX 5060 Ti (การ์ด 180 วัตต์ บวกส่วนอื่นราว 60 วัตต์) ใช้แบบเดียวกันราว {240 * 2 * 30 / 1000 * P['electricity_thb_per_kwh']:.0f} บาทต่อเดือน</p>
<h2>ตารางอ้างอิง: เครื่องที่เราไม่มี</h2>
<p>เราไม่มีการ์ดจอ NVIDIA หรือ Mac รุ่นใหม่ จึงใช้ตารางที่ชุมชน llama.cpp วัดด้วยไฟล์และคำสั่งเดียวกันทุกเครื่อง ตัวเลขเหล่านี้ไม่ใช่ของเรา</p>
<h3>Mac ({e(a['test'])})</h3>
{tbl(['ชิป', 'แบนด์วิดท์หน่วยความจำ (GB/s)', 'โทเคน/วินาที'], apple_rows, num=(1, 2))}
<p class="small">ที่มา: <a href="{a['src']}" rel="nofollow noopener">llama.cpp discussion #4167</a> · {e(a['note'])}</p>
{calib_txt}
<h3>การ์ดจอ NVIDIA ({e(n['test'])})</h3>
{tbl(['การ์ด', 'VRAM (GB)', 'โทเคน/วินาที'], nv_rows, num=(1, 2))}
<p class="small">ที่มา: <a href="{n['src']}" rel="nofollow noopener">llama.cpp discussion #15013</a></p>
<p>อ่านตารางนี้ยังไง: ความเร็วตอนตอบขึ้นกับแบนด์วิดท์หน่วยความจำเป็นหลัก ส่วนขนาดหน่วยความจำ (แรมของ Mac หรือ VRAM ของการ์ด) เป็นตัวกำหนดว่าโมเดลใหญ่แค่ไหน “ลง” ได้ ถ้าโมเดลใหญ่เกินหน่วยความจำ จะช้าลงหลายเท่าทันที</p>
<h2>คำตอบดิบทุกข้อ</h2>
<p>กดเปิดดูคำตอบเต็มของแต่ละโมเดล ไฟล์ข้อมูลดิบ (JSON) และสคริปต์ที่ใช้วัดอยู่ใน <a href="https://github.com/saranpol/localai-th/tree/main/bench" rel="noopener">GitHub ของโปรเจกต์</a> ใครมีเครื่องอื่นรันซ้ำได้</p>
{raw}
"""
    page("/benchmark/", f"ผลวัดจริง: โมเดล AI {len(B)} ตัวบน Mac 16GB ตอบภาษาไทยเร็วแค่ไหน กินไฟเท่าไร",
         "ความเร็ว (โทเคนและตัวอักษรไทยต่อวินาที) หน่วยความจำ ไฟที่กิน และคะแนนภาษาไทยของ Qwen, Gemma, Llama, Typhoon, gpt-oss บน Ollama วัดเองพร้อมคำตอบดิบ", body,
         jsonld=[{"@type": "Dataset", "name": "ผลวัดโมเดล AI บน Mac M2 Pro 16GB กับคำถามภาษาไทย", "description": "tokens/sec, Thai chars/sec, RAM, Thai quality grades", "url": SITE + "/benchmark/",
                  "creator": {"@type": "Organization", "name": "รัน AI เอง"}, "license": "https://creativecommons.org/licenses/by/4.0/", "dateModified": P["checked"]}])

    # ---------------- thai models ----------------
    graded = sorted([m for m in B if grade(m) is not None], key=lambda m: -grade(m))
    rows = [[mtag(m), B[m]["ram"] + " GB", f"{grade(m)}/10", e(GRADES[m]["note"])] for m in graded]
    cjk = [B[m]["name"] for m in B if S(m, "cjk_leak_runs")]
    body = f"""
<p class="stamp">จากการทดสอบ {thai_date(P['checked'])}</p>
<h1>โมเดล AI ตัวไหนตอบภาษาไทยดี ถ้ารันในเครื่องตัวเอง</h1>
<p class="lede read">เราให้ {len(B)} โมเดลตอบคำถามภาษาไทย 6 ข้อเดียวกัน (อธิบาย เขียนข้อความ สรุป แปล คิดเลข และความรู้วัฒนธรรมไทย) แล้วให้ Claude ตรวจ 2 รอบแยกกันโดยไม่เห็นชื่อโมเดล (<a href="/benchmark/">วิธีให้คะแนน</a>)</p>
<div class="verdict"><p><b>คำตอบสั้น:</b> เครื่องแรม 16GB ขึ้นไป ใช้ {mtag(mid) if mid else '–'} ภาษาไทยดีที่สุดในการทดสอบของเรา เครื่องแรม 8GB ใช้ {mtag(small) if small else '–'}</p></div>
<h2>เลือกตามแรมเครื่อง</h2>
<ul>
<li><b>แรม 8GB</b>: {mtag(small) if small else '–'} ใช้หน่วยความจำ {B[small]['ram'] if small else ''} GB ยังเหลือที่ให้โปรแกรมอื่น (Qwen3 8B ได้คะแนนสูงกว่าที่ {grade('qwen3:8b')}/10 แต่ใช้ {B['qwen3:8b']['ram']} GB ซึ่งเกินส่วนที่ Mac 8GB ให้ GPU ใช้ได้ราว 5.3GB จึงอาจช้าลงมาก)</li>
<li><b>แรม 16GB</b>: {mtag(mid) if mid else '–'} สมดุลที่สุดระหว่างความเร็วกับคุณภาพในเครื่องแบบเรา</li>
<li><b>แรม 24GB ขึ้นไป</b>: {big_line(mid, big)}</li>
</ul>
<h2>คะแนนภาษาไทยทุกโมเดล</h2>
{tbl(['โมเดล', 'หน่วยความจำ', 'คะแนน', 'ข้อสังเกตจากผู้ตรวจ'], rows, num=(1, 2)) if rows else '<p>กำลังตรวจ</p>'}
<h2>สิ่งที่เจอระหว่างทดสอบ</h2>
<ul>
<li>โจทย์เลขซื้อ 3 แถม 1 (คำตอบ 2,000 บาท) ตอบถูกตั้งแต่แรก {sum(1 for m in B if S(m,'math_correct') is True)} จาก {len(B)} โมเดล อีก {sum(1 for m in B if S(m,'math_correct') == 'fix')} ตัวตอบผิดก่อนแล้วแก้เอง โมเดลเล็กพลาดเกือบหมด อย่าใช้โมเดลในเครื่องคิดเงินโดยไม่ตรวจ</li>
<li>คำถามลอยกระทง ตอบถูก {sum(1 for m in B if S(m,'culture_correct') is True)} จาก {len(B)} โมเดล แม้แต่ตัวที่ตอบถูกก็ยังเติมรายละเอียดผิดได้ เช่น Gemma 4 12B บอกว่าลอยกระทง “มักตรงกับวันพฤหัสหรือวันศุกร์” ซึ่งไม่จริง ความรู้เรื่องไทยของโมเดลในเครื่องยังต้องตรวจซ้ำ</li>
<li>{('มีตัวอักษรจีนหรือภาษาอื่นหลุดมาในคำตอบของ ' + ', '.join(cjk)) if cjk else 'ไม่มีโมเดลไหนพ่นตัวอักษรจีนหรือภาษาอื่นปนมาในการทดสอบรอบนี้'}</li>
<li>Gemma 4 E4B ใช้หน่วยความจำ {B['gemma4:e4b']['ram'] if 'gemma4:e4b' in B else '–'}GB มากกว่า Gemma 4 12B ({B['gemma4:12b']['ram'] if 'gemma4:12b' in B else '–'}GB) ในเครื่องเรา (E4B มีพารามิเตอร์รวม 8.1B ไม่ใช่ 4B แต่ทำไมถึงกินมากกว่าตัว 12.4B เราไม่ได้ตรวจลึก ตัวเลขนี้คือที่ <code>ollama ps</code> รายงาน) ดูขนาดจริงด้วย <code>ollama ps</code> อย่าดูแค่ชื่อรุ่น</li>
<li>Gemma 4 เปิดโหมดคิดก่อนตอบเองเป็นค่าเริ่มต้น ทำให้รอนานขึ้นหลายวินาที ถ้าไม่ต้องการ ให้สั่ง <code>ollama run gemma4:e4b --think=false</code></li>
<li>DeepSeek-R1 8B ยังคิดก่อนตอบแม้สั่งปิด บางข้อคิดเป็นภาษาจีน ตอบเป็นภาษาอังกฤษ และบอกว่าลอยกระทงคือวันขึ้นปีใหม่จีน ไม่เหมาะกับงานภาษาไทย</li>
<li>{gptoss_line()}</li>
{typhoon_line()}
</ul>
<h2>ข้อจำกัดของการทดสอบนี้</h2>
<p>คำถาม 6 ข้อบอกภาพรวมได้ แต่ไม่ครอบคลุมทุกงาน ถ้างานของคุณเฉพาะทาง (กฎหมาย การแพทย์ โค้ด) ให้ลองด้วยเอกสารจริงของคุณ คำตอบเต็มทุกข้อเปิดดูได้ที่ <a href="/benchmark/">หน้าผลวัดจริง</a></p>
"""
    page("/thai-models/", "โมเดล AI ภาษาไทยตัวไหนดี ถ้ารันในเครื่อง (Ollama) ทดสอบจริง 6 คำถาม",
         "เทียบ Qwen 3.5, Gemma 4, Llama, Typhoon, gpt-oss กับคำถามภาษาไทยชุดเดียวกัน ให้คะแนนแบบไม่เห็นชื่อ เลือกตามแรมเครื่อง 8GB 16GB 24GB", body)

    # ---------------- calculator ----------------
    hw = [{"label": "เครื่องที่มีอยู่แล้ว (฿0)", "price": 0, "watts": pw}]
    for p in P["products"]:
        if p["kind"] in ("Mac", "การ์ดจอ"):
            w = CITED["macpower"]["rows"].get(p["id"], {"max": pw})["max"] if p["kind"] == "Mac" else CITED["tgp"]["rows"].get(p["id"], 200) + 60
            hw.append({"label": f"{p['name']} ({thb(p['price'])})", "price": p["price"], "watts": w})
    calc = {"hardware": hw, "subs": [{"id": s["id"], "name": s["name"], "thb": s["thb"]} for s in P["subscriptions"]], "rate": P["electricity_thb_per_kwh"]}
    m24 = PROD["mac-m6-24"]["price"]
    elec2 = pw * 2 * 30 / 1000 * P["electricity_thb_per_kwh"]
    body = f"""
<p class="stamp">ราคาเครื่องอัปเดต {thai_date(P['checked'])}</p>
<h1>คำนวณ: ซื้อเครื่องรัน AI เอง คืนทุนกี่เดือนเทียบกับจ่ายรายเดือน</h1>
<p class="lede read">เลือกเครื่อง ใส่ชั่วโมงใช้งานและค่าไฟของคุณ เครื่องคิดเลขจะบอกค่าใช้จ่ายต่อเดือนและจำนวนเดือนที่ต้องใช้กว่าจะถูกกว่าค่าสมาชิก</p>
<form class="calc" onsubmit="return false">
<label for="c-hw">เครื่องที่จะใช้</label><select id="c-hw"></select>
<label for="c-price">ราคาเครื่อง (บาท)</label><input id="c-price" type="number" min="0" step="100" inputmode="numeric">
<label for="c-months">ใช้กี่เดือนก่อนเปลี่ยนเครื่อง</label><input id="c-months" type="number" min="1" value="36" inputmode="numeric">
<label for="c-resale">ขายต่อได้กี่ % ของราคา</label><input id="c-resale" type="number" min="0" max="90" value="30" inputmode="numeric">
<label for="c-hours">ชั่วโมงที่โมเดลทำงานเต็มที่ต่อวัน</label><input id="c-hours" type="number" min="0" max="24" step="0.5" value="2" inputmode="decimal">
<label for="c-watts">ไฟส่วนที่เพิ่มตอนโมเดลทำงาน (วัตต์)</label><input id="c-watts" type="number" min="0" inputmode="numeric">
<label for="c-rate">ค่าไฟต่อหน่วย (บาท รวม VAT)</label><input id="c-rate" type="number" min="0" step="0.01" inputmode="decimal">
<label for="c-sub">เทียบกับ</label><select id="c-sub"></select>
<div class="res" aria-live="polite">
<div class="row"><span>ค่าเครื่องต่อเดือน (หักราคาขายต่อ)</span><span id="r-hw"></span></div>
<div class="row"><span>ค่าไฟต่อเดือน</span><span id="r-elec"></span></div>
<div class="row"><span>รวมต่อเดือนถ้ารันเอง</span><span id="r-local"></span></div>
<div class="row"><span>ค่าสมาชิกต่อเดือน</span><span id="r-sub"></span></div>
<p class="big" id="r-verdict"></p>
</div></form>
<h2>ตัวเลขที่ใส่ไว้ให้มาจากไหน</h2>
<ul>
<li>ราคาเครื่อง: ราคาที่ร้านแสดงวันที่ {thai_date(P['checked'])} ดูรายการพร้อมลิงก์ได้ที่ <a href="/budget/">หน้าซื้ออะไรดีตามงบ</a></li>
<li>ไฟของ Mac: ค่าสูงสุดที่ Apple ประกาศ (Mac mini M6 {pw} วัตต์, M5 Pro 145 วัตต์ <a href="{CITED['macpower']['src']}" rel="nofollow noopener">ที่มา</a>) ตอนโมเดลตอบจริงมักต่ำกว่านี้ ตัวเลขจึงเป็นกรณีกินไฟมาก ส่วน “เครื่องที่มีอยู่แล้ว” ใส่ {pw} วัตต์ไว้ก่อน แก้เป็นของเครื่องคุณได้</li>
<li>ราคาการ์ดจอคือราคาการ์ดอย่างเดียว คิดว่าคุณมีพีซีตั้งโต๊ะที่ใส่การ์ดได้อยู่แล้ว ถ้ายังไม่มี ให้บวกราคาเครื่องในช่องราคาเอง</li>
<li>ไฟของการ์ดจอ: กำลังไฟสูงสุดตามสเปกของ NVIDIA บวกส่วนอื่นของเครื่อง 60 วัตต์ (<a href="{CITED['tgp']['src']}" rel="nofollow noopener">ที่มา</a>) ใช้งานจริงมักต่ำกว่านี้ ตัวเลขจึงเป็นกรณีกินไฟมาก</li>
<li>ค่าไฟ: {e(P['electricity_note'])} ถ้าบ้านคุณใช้ไฟเกิน 400 หน่วยต่อเดือน หน่วยที่เพิ่มจะแพงกว่านี้ ใส่ค่าจากบิลของคุณได้</li>
<li>ค่าสมาชิก: ราคา USD คูณอัตรา {FX} บาท (วันที่ {thai_date(P['fx_date'])}) บวก VAT 7%</li>
</ul>
{subs_table()}
<h2>ตัวอย่างที่คิดให้แล้ว</h2>
<p><b>ซื้อ Mac mini M6 แรม 24GB ({thb(m24)}) มาแทน ChatGPT Plus</b> ใช้ 36 เดือน ขายต่อได้ 30% ใช้วันละ 2 ชั่วโมง: ค่าเครื่องตกเดือนละ {thb(m24 * 0.7 / 36)} บวกค่าไฟราว {thb(elec2)} รวม {thb(m24 * 0.7 / 36 + elec2)} แพงกว่าค่า Plus ({thb(PLUS)}) และยังได้โมเดลที่เก่งน้อยกว่า</p>
<p><b>มี Mac แรม 16GB อยู่แล้ว</b>: จ่ายแค่ค่าไฟราว {thb(elec2)} ต่อเดือน ถ้างานของคุณคือร่างอีเมล สรุปข้อความ แปลสั้น ๆ โมเดลขนาด 4–9B ทำได้ดีพอ ใช้แทนบริการฟรีได้</p>
<p><b>สรุปเอกสาร 2,000 ชิ้นต่อวันด้วยสคริปต์</b>: แบบนี้ค่าสมาชิกรายเดือนใช้ไม่ได้ (มีลิมิตและห้ามใช้แบบอัตโนมัติ) ต้องเทียบกับค่า API ซึ่งคิดตามโทเคน (จำนวนโทเคนต่อวัน × ราคาต่อโทเคนของผู้ให้บริการ) เครื่องคิดเลขนี้ยังไม่มีโหมด API งานปริมาณมากและเนื้อหาไม่ซับซ้อนเป็นกรณีที่เครื่องของตัวเองมีโอกาสคุ้มที่สุด</p>
"""
    page("/calculator/", "คำนวณความคุ้ม: ซื้อเครื่องรัน AI เอง vs จ่าย ChatGPT Plus / Claude Pro / Gemini รายเดือน",
         "เครื่องคิดเลขคืนทุน ใส่ราคาเครื่อง ค่าไฟ PEA/MEA ชั่วโมงใช้งาน เทียบกับค่าสมาชิก ChatGPT Plus, Claude Pro, Google AI Pro พร้อมไฟที่วัดจริง", body,
         scripts=f"<script>window.CALC={json.dumps(calc, ensure_ascii=False)}</script><script src='/calc.js?v={VER}' defer></script>")

    # ---------------- budget ----------------
    m6r = next((r for r in CITED["apple"]["rows"] if r[0].startswith("M6")), None)
    m5p = next((r for r in CITED["apple"]["rows"] if r[0].startswith("M5 Pro")), None)
    body = f"""
<p class="stamp">ราคาจากร้านวันที่ {thai_date(P['checked'])}</p>
<h1>ซื้ออะไรดีถ้าจะรัน AI ในเครื่อง แยกตามงบ</h1>
<p class="lede read">ปี 2569 ราคาแรมและการ์ดจอแพงขึ้นมาก เพราะชิปหน่วยความจำขาดตลาด RTX 5060 Ti 16GB ตอนนี้ราว {thb(PROD['rtx5060ti-16']['price'])} แรม DDR5 32GB ราว {thb(PROD['ddr5-32']['price'])} ก่อนซื้อ ลองกับเครื่องที่มีก่อนเสมอ</p>
<h2>งบ ฿0: ใช้เครื่องที่มีอยู่</h2>
<ul>
<li><b>Mac ชิป M1 ขึ้นไป แรม 8GB</b>: ใช้โมเดล 3–4B ได้ เช่น {mtag(small) if small else 'Qwen 3.5 4B'}</li>
<li><b>Mac แรม 16GB</b>: แบบเดียวกับเครื่องที่เราวัด ใช้โมเดลถึง 9B ได้สบาย 12–14B ก็ลงได้ (Qwen3 14B ใช้ 9.7GB บนเครื่องเราขณะเปิดโปรแกรมอื่นอยู่) แต่เหลือที่ให้งานอื่นน้อย</li>
<li><b>พีซีมีการ์ดจอ NVIDIA VRAM 8GB</b>: โมเดล 7–8B ลงการ์ดได้ทั้งก้อน</li>
<li><b>พีซีไม่มีการ์ดจอ</b>: รันบนซีพียูได้แต่ช้า ใช้โมเดล 3–4B ถ้าแรมน้อยกว่า 16GB การเพิ่มแรมช่วยให้โหลดโมเดลได้ แต่ไม่ได้ทำให้เร็วขึ้น</li>
</ul>
<h2>งบราว ฿10,000: เพิ่มแรมพีซีเดิม</h2>
<p>ถ้าพีซีไม่มีการ์ดจอแต่แรมน้อยกว่า 16GB การเพิ่มแรมเป็น 32GB ทำให้โหลดโมเดล 8B ได้ (ยังรันบนซีพียู จึงช้า) คุ้มเมื่อเครื่องใช้แรม DDR4 อยู่แล้วและมีช่องว่าง</p>
{buy('ddr4-32', 'เฉพาะพีซีที่ใช้แรม DDR4 และมีแรมน้อยกว่า 16GB เช็กสเปกเมนบอร์ดก่อนซื้อ')}
<h2>งบราว ฿15,000–25,000: เพิ่มการ์ดจอในพีซีเดิม</h2>
<p>ถ้ามีพีซีตั้งโต๊ะอยู่แล้ว การ์ด NVIDIA VRAM 12GB เป็นทางที่ถูกที่สุดในรายการของเราที่ทำให้โมเดล 8B ตอบเร็ว ตามตารางอ้างอิง RTX 3060 12GB ทำได้ราว {CITED['nvidia']['rows'][0][2]} โทเคน/วินาทีกับโมเดล 7B เร็วกว่า Mac M2 Pro ของเราราวสองเท่า</p>
{buy('rtx3060-12')}
<p>ถ้าดิสก์เหลือไม่ถึง 100GB ซื้อ SSD เพิ่ม (โมเดลแต่ละตัวกินพื้นที่ 3–15GB) ไม่จำเป็นถ้ามีที่ว่างพอ</p>
{buy('ssd-1tb', 'ไม่บังคับ ซื้อเมื่อดิสก์เหลือน้อย รวมกับการ์ดแล้วราว ' + thb(PROD['rtx3060-12']['price'] + PROD['ssd-1tb']['price']))}
<div class="verdict warn"><p><b>เช็กก่อนซื้อการ์ด</b> พาวเวอร์ซัพพลายควรมี 550 วัตต์ขึ้นไปและมีสายไฟเลี้ยงการ์ด (PCIe 8-pin) เคสต้องยาวพอ และเมนบอร์ดมีช่อง PCIe x16 ว่าง</p></div>
<h2>งบราว ฿30,000–40,000: Mac mini หรือการ์ด 16GB</h2>
<p><b>ถ้ายังไม่มีคอม</b> Mac mini M6 แรม 24GB คือเครื่องทั้งเครื่องในงบนี้ แรม 24GB น่าจะรับโมเดล 12–14B ได้สบายพร้อมเปิดงานอื่น (เราวัดบนเครื่อง 16GB ยังลงได้ แต่ไม่ได้วัดบน 24GB) ตามตารางอ้างอิง ชิป M6 ทำความเร็ว {m6r[2] if m6r else '–'} โทเคน/วินาที ใกล้กับเครื่อง M2 Pro ที่เราวัด ผลวัดในเว็บนี้จึงใช้ประมาณได้</p>
{buy('mac-m6-24')}
{buy('mac-m6-16', 'รุ่นแรม 16GB ถูกกว่า ฿7,000 แต่ได้เท่าเครื่องที่เราวัด ถ้าตั้งใจใช้ AI จริงจัง เลือก 24GB')}
<p><b>ถ้ามีพีซีอยู่แล้ว</b> RTX 5060 Ti 16GB รันโมเดล 14B บนการ์ดได้ทั้งก้อน และเร็วกว่า Mac mini M6 ราว {CITED['nvidia']['rows'][2][2] / (m6r[2] if m6r else 35.7):.1f} เท่าในการทดสอบมาตรฐาน</p>
{buy('rtx5060ti-16')}
<h2>งบราว ฿55,000–65,000: เร็วขึ้นอีกขั้น</h2>
<p>Mac mini M5 Pro แรม 24GB เร็วกว่า M6 เกือบเท่าตัว ({m5p[2] if m5p else '–'} เทียบ {m6r[2] if m6r else '–'} โทเคน/วินาทีในตารางอ้างอิง) เพราะแบนด์วิดท์หน่วยความจำสูงกว่า ส่วน RTX 5070 Ti มี VRAM 16GB เท่า 5060 Ti แต่เร็วกว่า</p>
{buy('mac-m5pro-24')}
{buy('rtx5070ti-16')}
<h2>งบเกิน ฿100,000</h2>
<div class="verdict warn"><p><b>ไม่แนะนำ: RTX 5090 32GB</b> ราคาตอนนี้ {thb(PROD['rtx5090-32']['price'])} เท่ากับค่า ChatGPT Plus {PROD['rtx5090-32']['price'] / PLUS / 12:.0f} ปี เหมาะกับคนที่ทำงานวิจัยหรือรับงานที่ต้องการโมเดลใหญ่มากจริง ๆ เท่านั้น ถ้าอยากรันโมเดลราว 30B การ์ด VRAM 24GB มือสอง (เช่น RTX 3090) ถูกกว่ามาก แต่ต้องเช็กสภาพและประกันเอง เราไม่มีลิงก์ให้</p></div>
{buy('rtx5090-32')}
<h2>โมเดลขนาดไหนต้องใช้หน่วยความจำเท่าไร</h2>
{tbl(['ขนาดโมเดล', 'ใช้หน่วยความจำราว (ไฟล์ 4 บิต)', 'การ์ด/เครื่องที่พอ', 'ที่มา'], [
        ['3–4B', '2.6–4.1 GB', 'การ์ด 6–8GB, Mac 8GB', 'วัดเอง (Llama 3.2 3B, Qwen 3.5 4B)'],
        ['7–9B', '5.1–7.7 GB', 'การ์ด 8GB (ตึง) หรือ 12GB, Mac 16GB', 'วัดเอง (Qwen3 8B, Qwen 3.5 9B)'],
        ['12–14B', '7.7–9.7 GB', 'การ์ด 12–16GB, Mac 16GB ขึ้นไป', 'วัดเอง (Gemma 4 12B, Qwen3 14B)'],
        ['20B', 'ราว 13 GB', 'การ์ด 16GB, Mac 24GB', 'วัดเอง (gpt-oss 20B ล้นบนเครื่อง 16GB)'],
        ['27–32B', 'ราว 18–20 GB', 'การ์ด 24GB, Mac 32GB ขึ้นไป', 'หน้าโมเดลของ Ollama (gemma4:31b 20GB)'],
    ])}
<p class="small">ตัวเลขรวมพื้นที่สำหรับบริบท 4,096 โทเคนแล้ว ถ้าจะป้อนเอกสารยาว ต้องเผื่อหน่วยความจำเพิ่มอีก</p>
<h2>ตัวเลือกอื่นที่เราไม่ได้ใส่ลิงก์</h2>
<ul>
<li><b>RTX 3090 24GB มือสอง</b>: VRAM 24GB ราคาต่อ GB ถูกที่สุดสำหรับโมเดลราว 30B แต่กินไฟ 350 วัตต์ ต้องเช็กสภาพและประกันเอง</li>
<li><b>การ์ด AMD</b>: Ollama รองรับการ์ด AMD บางรุ่นผ่าน ROCm แต่โปรแกรม AI อื่น ๆ รองรับน้อยกว่า NVIDIA</li>
<li><b>Intel Arc B580 12GB</b>: VRAM 12GB ราคาถูก แต่การใช้กับ Ollama ต้องตั้งค่าเพิ่มและรองรับน้อยกว่า เราไม่ได้ทดสอบ</li>
<li><b>โน้ตบุ๊กเกมมิ่ง</b>: การ์ดในโน้ตบุ๊กชื่อเดียวกับรุ่นตั้งโต๊ะมักมี VRAM น้อยกว่าและช้ากว่า (เช่น RTX 5060 โน้ตบุ๊ก VRAM 8GB) ดู VRAM ในสเปกจริงก่อนซื้อ</li>
</ul>
<h2>งบเท่ากัน เลือกอะไร</h2>
<ul>
<li>อยากได้เครื่องเงียบ กินไฟน้อย ใช้ทำงานอื่นด้วย: Mac mini</li>
<li>มีพีซีอยู่แล้ว อยากได้ความเร็วต่อบาทสูงสุด: การ์ดจอ NVIDIA</li>
<li>อยากรันโมเดลราว 30B: ไฟล์แบบ Q4 ใหญ่ราว 18–20GB (เช่น <code>gemma4:31b</code> 20GB ตามหน้า Ollama) ลงการ์ด VRAM 24GB ได้ หรือใช้ Mac แรม 32GB ขึ้นไป (Mac ให้ GPU ใช้ได้ราว 2 ใน 3 ของแรม) อ่านต่อที่ <a href="/mac-vs-pc/">Mac หรือการ์ดจอ</a></li>
</ul>
<p class="small">ราคาเปลี่ยนได้ทุกวัน กดลิงก์เพื่อดูราคาล่าสุดที่ร้าน</p>
"""
    page("/budget/", f"สเปคคอมรัน AI ในเครื่อง งบ 0 ถึง 60,000 บาท (ราคา {thai_date(P['checked'])})",
         "แนะนำการ์ดจอ RTX 3060 12GB, RTX 5060 Ti 16GB, Mac mini M6 24GB, M5 Pro สำหรับรัน LLM ในเครื่อง พร้อมราคาล่าสุดและผลวัดความเร็ว", body)

    # ---------------- mac vs pc ----------------
    body = f"""
<h1>รัน AI ในเครื่อง: Mac หรือพีซีการ์ดจอ NVIDIA ดีกว่า</h1>
<p class="lede read">สองอย่างที่ตัดสินทุกอย่างคือ หน่วยความจำมีเท่าไร (โมเดลใหญ่แค่ไหนลงได้) และหน่วยความจำส่งข้อมูลเร็วแค่ไหน (ตอบเร็วแค่ไหน)</p>
<h2>ถ้าจะซื้อ Mac mini เลือกแรมเท่าไร</h2>
{tbl(['รุ่น', 'ราคาวันนี้', 'โมเดลที่ลงสบาย', 'เหมาะกับ'], [
        [f"<a href='/budget/'>Mac mini M6 แรม 16GB</a>", thb(PROD['mac-m6-16']['price']), 'ถึง 14B (เราวัด Gemma 4 12B และ Qwen3 14B บนแรม 16GB ได้) แต่เหลือที่ให้งานอื่นน้อย', 'ลองใช้ (แรมเท่ากับ MacBook Pro M2 Pro ที่เราวัด)'],
        [f"<a href='/budget/'>Mac mini M6 แรม 24GB</a>", thb(PROD['mac-m6-24']['price']), 'Gemma 4 12B / Qwen3 14B สบาย ๆ พร้อมเปิดงานอื่น', '<b>คุ้มที่สุดสำหรับคนส่วนใหญ่</b>'],
        [f"<a href='/budget/'>Mac mini M5 Pro แรม 24GB</a>", thb(PROD['mac-m5pro-24']['price']), 'เท่ารุ่น 24GB แต่ตอบเร็วเกือบเท่าตัว', 'ใช้ทั้งวันหรืองานอัตโนมัติ'],
    ])}
<p class="small">แรมของ Mac อัปเกรดทีหลังไม่ได้ ถ้าลังเลระหว่าง 16 กับ 24GB เลือก 24GB โมเดลราว 30B แบบ Q4 ต้องใช้ราว 18–20GB จึงควรใช้แรม 32GB ขึ้นไป (เรายังไม่ได้วัด)</p>
<h2>ต่างกันตรงไหน</h2>
{tbl(['', 'Mac (Apple Silicon)', 'พีซี + การ์ดจอ NVIDIA'], [
        ['หน่วยความจำที่โมเดลใช้', 'แรมของเครื่องทั้งก้อน (ใช้ได้ราว 2 ใน 3 สำหรับ GPU)', 'VRAM ของการ์ดเท่านั้น ถ้าล้นจะช้าลงมาก'],
        ['แบนด์วิดท์หน่วยความจำ (ตัวกำหนดความเร็วตอนตอบ)', f"M6 {m6r[1] if m6r else '–'} GB/s, M5 Pro {m5p[1] if m5p else '–'} GB/s (M2 Pro ของเรา 200)", 'RTX 3060 360 GB/s, 5060 Ti 448 GB/s, 5070 Ti 896 GB/s (สเปก NVIDIA)'],
        ['ความเร็วโมเดล 7B (ตารางอ้างอิง LLaMA 7B Q4_0; M2 Pro ของเราได้ 39 ในการทดสอบเดียวกัน และราว 28 กับ Qwen3 8B ผ่าน Ollama)', f"M6 ราว {m6r[2] if m6r else '–'}, M5 Pro ราว {m5p[2] if m5p else '–'} โทเคน/วินาที", f"RTX 3060 ราว {CITED['nvidia']['rows'][0][2]}, 5060 Ti ราว {CITED['nvidia']['rows'][2][2]} โทเคน/วินาที"],
        ['ไฟที่กินตอนทำงาน', f"Mac mini M6 สูงสุด {pw} วัตต์ทั้งเครื่อง (สเปก Apple)", 'การ์ดอย่างเดียว 170–575 วัตต์ตามสเปก'],
        ['เสียง', 'เงียบเกือบตลอด', 'พัดลมการ์ดดังเมื่อทำงานหนัก'],
        ['อัปเกรดทีหลัง', 'อัปเกรดแรมไม่ได้ ต้องเลือกตอนซื้อ', 'เปลี่ยนการ์ดได้'],
        ['โปรแกรม', 'Ollama, LM Studio (MLX) ใช้ง่าย', 'Ollama, LM Studio, llama.cpp รองรับดีที่สุด'],
    ])}
<p class="small">ความเร็วจากตารางอ้างอิงของชุมชน llama.cpp ดูที่มาที่ <a href="/benchmark/">หน้าผลวัดจริง</a> · แบนด์วิดท์การ์ดจาก <a href="https://www.nvidia.com/en-us/geforce/graphics-cards/compare/" rel="nofollow noopener">หน้าเทียบสเปกของ NVIDIA</a></p>
<p>ตัวเลขโทเคน/วินาทีข้างบนคือช่วง “พิมพ์คำตอบ” ซึ่งขึ้นกับแบนด์วิดท์ ส่วนช่วง “อ่านคำถาม” (เช่นวางเอกสารยาว ๆ ให้สรุป) ขึ้นกับพลังประมวลผลของ GPU ซึ่งการ์ด NVIDIA เร็วกว่า Mac หลายเท่า ถ้างานของคุณคือป้อนเอกสารยาว การ์ดจอได้เปรียบมากกว่าที่ตารางนี้บอก</p>
<p>Mac ได้เปรียบเมื่อโมเดลใหญ่กว่า VRAM ของการ์ด เช่นโมเดลราว 30B (ไฟล์ 18–20GB) ลงการ์ด 16GB ไม่ได้ แต่ลง Mac แรม 32GB ได้แบบตึง ๆ (GPU ใช้ได้ราว 21GB เหลือที่ให้บริบทน้อย ถ้าเน้นโมเดลขนาดนี้ Mac 48GB สบายกว่า เราไม่ได้วัด) macOS ให้ GPU ใช้แรมได้ราว 2 ใน 3 โดยค่าเริ่มต้น คนที่ชำนาญปรับเพิ่มได้ด้วย <code>sudo sysctl iogpu.wired_limit_mb=…</code> (ค่ากลับเป็นค่าเดิมเมื่อรีสตาร์ต ตั้งสูงเกินไปเครื่องจะค้าง)</p>
<h2>สิ่งที่เราเห็นจากเครื่องเราเอง</h2>
<ul>
<li>บน Mac 16GB โมเดลขนาด 12–14B ใช้หน่วยความจำราว 9–10GB เหลือให้ macOS และเบราว์เซอร์ไม่มาก ถ้าเปิดแท็บเยอะจะเริ่มอืด</li>
<li>{('gpt-oss 20B บนเครื่อง 16GB ' + ('ลงบน GPU ไม่หมด (' + e(B['gpt-oss:20b']['proc']) + ') จึงช้ากว่าที่ควร' if '100% GPU' not in B['gpt-oss:20b']['proc'] else 'ลงได้แต่ตึงมาก')) if 'gpt-oss:20b' in B else 'โมเดลขนาด 20B ขึ้นไปควรใช้เครื่องหน่วยความจำ 24GB ขึ้นไป'}</li>
<li>Ollama 0.40 ใช้เอนจิน MLX ของ Apple กับโมเดลรุ่นใหม่อย่าง Gemma 4 และ Qwen 3.5 บน Mac อัตโนมัติ (เห็นได้จากคอลัมน์ RUNNER ของ <code>ollama ps</code>)</li>
</ul>
<h2>สรุป</h2>
<div class="verdict"><p><b>เลือก Mac</b> ถ้ายังไม่มีคอม อยากได้เครื่องเงียบ ใช้ทำงานอื่นด้วย หรืออยากรันโมเดลใหญ่ด้วยงบที่ต่ำกว่าการ์ดจอ VRAM เยอะ</p>
<p><b>เลือกการ์ดจอ</b> ถ้ามีพีซีตั้งโต๊ะอยู่แล้ว ต้องการความเร็วสูงสุดต่อบาท หรือจะทำงานภาพ (Stable Diffusion, ComfyUI) ซึ่งการ์ด NVIDIA รองรับดีกว่ามาก</p></div>
<p>ดูรุ่นและราคาที่ <a href="/budget/">หน้าซื้ออะไรดีตามงบ</a></p>
"""
    page("/mac-vs-pc/", "Mac mini หรือการ์ดจอ NVIDIA สำหรับรัน LLM ในเครื่อง เทียบความเร็ว ไฟ ราคา",
         "เทียบ Mac M6/M5 Pro กับ RTX 3060, 5060 Ti สำหรับรัน AI ในเครื่อง หน่วยความจำ ความเร็ว ไฟที่กิน เสียง อัปเกรด พร้อมผลวัดจริงบน Mac 16GB", body)

    # ---------------- install ollama ----------------
    q = B.get("qwen3.5:4b")
    body = f"""
<h1>ติดตั้ง Ollama และรัน AI ภาษาไทยในเครื่อง ทีละขั้น (Mac และ Windows)</h1>
<p class="lede read">Ollama เป็นโปรแกรมฟรีที่โหลดและรันโมเดล AI ในเครื่องด้วยคำสั่งเดียว เราใช้ตัวนี้วัดผลทุกตัวในเว็บนี้ (เวอร์ชัน 0.40.21)</p>
<h2>บน Mac</h2>
<ol class="steps">
<li>ต้องเป็น Mac ชิป Apple (M1 ขึ้นไป) แรม 8GB ขึ้นไป</li>
<li>ดาวน์โหลดจาก <a href="https://ollama.com/download" rel="noopener">ollama.com/download</a> ลากแอปไปไว้ใน Applications แล้วเปิด หรือถ้าใช้ Homebrew พิมพ์ <code>brew install ollama</code> แล้ว <code>ollama serve</code></li>
<li>เปิด Terminal: กด <kbd>Cmd</kbd>+<kbd>Space</kbd> พิมพ์ <code>Terminal</code> แล้วกด Enter จะได้หน้าต่างตัวหนังสือ พิมพ์ <code>ollama run qwen3.5:4b</code> แล้วกด Enter ครั้งแรกจะดาวน์โหลดไฟล์ราว 3–4GB</li>
<li>พิมพ์คำถามภาษาไทยได้เลย กด Ctrl+D เพื่อออก</li>
<li>ไม่อยากพิมพ์คำสั่ง: เปิดแอป Ollama (ไอคอนรูปลามา) จะมีหน้าต่างแชท เลือกโมเดลจากเมนูด้านล่างแล้วพิมพ์ได้เหมือน ChatGPT</li>
</ol>
<h2>บน Windows</h2>
<ol class="steps">
<li>ดาวน์โหลดตัวติดตั้งจาก <a href="https://ollama.com/download" rel="noopener">ollama.com/download</a> แล้วติดตั้งตามปกติ</li>
<li>ถ้ามีการ์ด NVIDIA ให้อัปเดตไดรเวอร์ล่าสุดก่อน Ollama จะใช้การ์ดเองอัตโนมัติ</li>
<li>เปิด PowerShell: กดปุ่ม Windows พิมพ์ <code>PowerShell</code> แล้วกด Enter จากนั้นพิมพ์ <code>ollama run qwen3.5:4b</code> แล้วกด Enter</li>
</ol>
<h2>บน Linux</h2>
<ol class="steps">
<li>พิมพ์ <code>curl -fsSL https://ollama.com/install.sh | sh</code> สคริปต์ทางการจะติดตั้งและตั้งเป็นบริการ systemd ให้</li>
<li>เช็กว่าทำงาน: <code>systemctl status ollama</code> แล้วรัน <code>ollama run qwen3.5:4b</code></li>
<li>ถ้าเป็นเซิร์ฟเวอร์ อย่าเปิดพอร์ต 11434 ออกอินเทอร์เน็ต API ของ Ollama ไม่มีรหัสผ่าน ให้เรียกผ่าน localhost หรือ VPN เท่านั้น</li>
</ol>
<h2>วัดความเร็วเครื่องคุณเองได้</h2>
<p>ใส่ <code>--verbose</code> ท้ายคำสั่ง Ollama จะบอกความเร็วหลังตอบเสร็จ ค่า <code>eval rate</code> คือโทเคนต่อวินาที เทียบกับตารางของเราได้เลย ข้างล่างคือผลจริงจากเครื่องเรา</p>
<pre><code>{e(OLLAMA_DEMO)}</code></pre>
<h2>คำสั่งที่ใช้บ่อย</h2>
{tbl(['คำสั่ง', 'ทำอะไร'], [
        ['<code>ollama list</code>', 'ดูโมเดลที่โหลดไว้ในเครื่อง'],
        ['<code>ollama ps</code>', 'ดูโมเดลที่กำลังเปิดอยู่ ใช้หน่วยความจำเท่าไร อยู่บน GPU กี่ %'],
        ['<code>ollama pull gemma4:12b</code>', 'โหลดโมเดลไว้ก่อนโดยยังไม่เปิด'],
        ['<code>ollama rm gemma4:12b</code>', 'ลบโมเดลเพื่อคืนพื้นที่ดิสก์'],
        ['<code>ollama run gemma4:e4b --think=false</code>', 'ปิดโหมดคิดก่อนตอบ ตอบไวขึ้น'],
        ['<code>ollama stop qwen3.5:4b</code>', 'ปิดโมเดลคืนหน่วยความจำทันที (ปกติจะปิดเองหลังไม่ใช้ 5 นาที)'],
    ])}
<h2>โมเดลที่แนะนำให้เริ่ม</h2>
<ul>
<li>แรม 8GB: <code>ollama run {e(small or 'qwen3.5:4b')}</code></li>
<li>แรม 16GB: <code>ollama run {e(mid or 'qwen3.5:9b')}</code></li>
<li>แรม 24GB ขึ้นไป: <code>ollama run {e(big or 'gemma4:12b')}</code> แล้วลองตัวใหญ่ขึ้นอย่าง <code>gemma4:26b</code> (เรายังไม่ได้วัด เพราะเครื่องเราแรมไม่พอ)</li>
</ul>
<p>เหตุผลและคะแนนภาษาไทยอยู่ที่ <a href="/thai-models/">หน้าโมเดลภาษาไทย</a></p>
<h2>ถ้ามีปัญหา</h2>
<details><summary>ตอบช้ามาก หรือเครื่องค้าง</summary><p>โมเดลใหญ่เกินหน่วยความจำ ดูด้วย <code>ollama ps</code> ถ้าคอลัมน์ PROCESSOR ไม่ใช่ 100% GPU ให้เปลี่ยนเป็นโมเดลเล็กลง หรือปิดโปรแกรมอื่น</p></details>
<details><summary>ตอบภาษาอังกฤษ หรือมีภาษาจีนปน</summary><p>บอกในคำถามว่า “ตอบเป็นภาษาไทย” และเลือกโมเดลที่ได้คะแนนภาษาไทยสูงในตารางของเรา</p></details>
<details><summary>อยากได้หน้าแชทแบบ ChatGPT</summary><p>แอป Ollama บน Mac และ Windows มีหน้าต่างแชทให้แล้ว หรือใช้ <a href="/install-lm-studio/">LM Studio</a> ซึ่งเป็นโปรแกรมแชทเต็มรูปแบบ</p></details>
<details><summary>อยากเรียกจากโปรแกรมที่เขียนเอง</summary><p>Ollama เปิด API ที่ <code>http://localhost:11434</code> ตัวอย่าง: <code>curl http://localhost:11434/api/generate -d '{{"model":"qwen3.5:4b","prompt":"สวัสดี","stream":false}}'</code></p></details>
"""
    page("/install-ollama/", "วิธีติดตั้ง Ollama รัน AI ภาษาไทยในเครื่อง Mac / Windows ทีละขั้น (2569)",
         "สอนติดตั้ง Ollama ใช้ Qwen 3.5, Gemma 4 ภาษาไทย คำสั่งที่ใช้บ่อย วัดความเร็วด้วย --verbose แก้ปัญหาช้า ภาษาจีนปน พร้อมผลจริงจากเครื่องเรา", body,
         jsonld=[{"@type": "HowTo", "name": "ติดตั้ง Ollama บน Mac", "step": [
             {"@type": "HowToStep", "text": "ดาวน์โหลด Ollama จาก ollama.com/download แล้วเปิดแอป"},
             {"@type": "HowToStep", "text": "เปิด Terminal พิมพ์ ollama run qwen3.5:4b"},
             {"@type": "HowToStep", "text": "พิมพ์คำถามภาษาไทย กด Ctrl+D เพื่อออก"}]}])

    # ---------------- install lm studio ----------------
    mx = MLX_CMP
    mx_txt = (f"<p>เราทดสอบโมเดลเดียวกัน (Qwen3 8B แบบ 4 บิต) ด้วยเอนจิน MLX ผ่าน mlx-lm {e(mx['ver'])} ซึ่งเป็นเอนจินเดียวกับที่ LM Studio ใช้บน Mac ได้ <b>{mx['mlx_tps']} โทเคน/วินาที</b> "
              f"เทียบกับ Ollama ที่รันไฟล์ GGUF ผ่าน llama.cpp ได้ {mx['ollama_tps']} โทเคน/วินาที ใช้คำถามเดียวกัน ({e(mx['prompt'])}) เร็วกว่าราว {round((mx['mlx_tps']/mx['ollama_tps']-1)*100)}% บนเครื่อง Mac ของเรา ข้อแม้: ไฟล์โมเดลสองแบบไม่ได้บีบอัดแบบเดียวกันเป๊ะ (MLX 4 บิต กับ GGUF Q4_K_M) และ Ollama รุ่นใหม่ก็เริ่มใช้ MLX กับบางโมเดลแล้ว เช่น Gemma 4 และ Qwen 3.5</p>") if mx else ""
    body = f"""
<h1>ติดตั้ง LM Studio รัน AI ในเครื่องแบบมีหน้าจอแชท (ไม่ต้องพิมพ์คำสั่ง)</h1>
<p class="lede read">LM Studio เป็นโปรแกรมฟรี มีหน้าค้นหาและดาวน์โหลดโมเดล กับหน้าแชทคล้าย ChatGPT เหมาะกับคนที่ไม่อยากใช้ Terminal</p>
<h2>เครื่องที่ใช้ได้</h2>
<ul>
<li>Mac ชิป Apple (M1 ขึ้นไป) macOS 14 ขึ้นไป แนะนำแรม 16GB ขึ้นไป (Intel Mac ใช้ไม่ได้)</li>
<li>Windows 64 บิต ซีพียูรองรับ AVX2 แนะนำแรม 16GB และการ์ดจอ VRAM 4GB ขึ้นไป</li>
<li>Linux (Ubuntu 20.04 ขึ้นไป) แบบ AppImage</li>
</ul>
<p class="small">ที่มา: <a href="https://lmstudio.ai/docs/app/system-requirements" rel="nofollow noopener">LM Studio system requirements</a></p>
<h2>ขั้นตอน</h2>
<ol class="steps">
<li>ดาวน์โหลดจาก <a href="https://lmstudio.ai" rel="noopener">lmstudio.ai</a> ติดตั้งแล้วเปิดโปรแกรม</li>
<li>ไปที่แท็บค้นหา (รูปแว่นขยาย) พิมพ์ชื่อโมเดล เช่น <code>qwen3.5</code> หรือ <code>gemma-4</code></li>
<li>บน Mac เลือกไฟล์ที่ระบุว่า <b>MLX</b> ซึ่งเร็วกว่าบนชิป Apple บน Windows เลือกไฟล์ <b>GGUF</b> ขนาด Q4_K_M</li>
<li>ดูขนาดไฟล์ให้ไม่เกินราว 2 ใน 3 ของแรม (Mac) หรือไม่เกิน VRAM (การ์ดจอ) LM Studio จะเตือนถ้าใหญ่เกิน</li>
<li>กดดาวน์โหลด แล้วไปที่แท็บแชท เลือกโมเดลจากแถบด้านบน เริ่มคุยได้</li>
</ol>
<h2>ควรโหลดโมเดลไหนก่อน</h2>
<p>พิมพ์ชื่อนี้ในช่องค้นหาของ LM Studio (เลือกตัวเดียวกับที่ได้คะแนนภาษาไทยดีใน <a href="/thai-models/">หน้าโมเดลภาษาไทย</a>)</p>
<ul>
<li>แรม 8GB: <code>qwen3.5 4b</code> ไฟล์ราว 3GB</li>
<li>แรม 16GB: <code>gemma-4 12b</code> หรือ <code>gemma-4 e4b</code> ถ้าอยากได้ความเร็ว</li>
<li>แรม 24GB ขึ้นไป: <code>gemma-4 12b</code> แบบ 8 บิต (Q8) คุณภาพดีขึ้นอีกนิด</li>
</ul>
<p>ตอนคุย พิมพ์บอกในคำถามว่า “ตอบเป็นภาษาไทย” ถ้าโมเดลตอบเป็นภาษาอังกฤษ ไปที่การตั้งค่า System Prompt แล้วใส่ “ตอบเป็นภาษาไทยเสมอ”</p>
<h2>MLX เร็วกว่าจริงไหม</h2>
{mx_txt or '<p>กำลังวัด</p>'}
<p>ข้อสังเกต: Ollama 0.40 ก็ใช้ MLX กับโมเดลรุ่นใหม่บางตัวบน Mac แล้ว (Gemma 4, Qwen 3.5) ความต่างระหว่างสองโปรแกรมจึงเหลือน้อยกว่าเมื่อก่อน เลือกตามความถนัด ชอบหน้าจอ เลือก LM Studio ชอบคำสั่งหรือจะเขียนโปรแกรมเรียกใช้ เลือก <a href="/install-ollama/">Ollama</a></p>
<h2>ใช้ LM Studio เป็นเซิร์ฟเวอร์</h2>
<p>ในแท็บ Developer เปิด Local Server แล้วเรียกผ่าน API แบบเดียวกับ OpenAI ที่ <code>http://localhost:1234/v1</code> โปรแกรมที่รองรับ OpenAI API อยู่แล้วชี้มาที่นี่ได้เลย</p>
<p class="small">ขั้นตอนหน้านี้อ้างอิงเอกสารทางการของ LM Studio ส่วนตัวเลขความเร็ว MLX วัดบนเครื่องเรา</p>
"""
    page("/install-lm-studio/", "วิธีติดตั้ง LM Studio รัน AI ในเครื่องแบบมีหน้าแชท + MLX เร็วกว่า Ollama ไหม (วัดจริง)",
         "สอนติดตั้ง LM Studio บน Mac/Windows เลือกไฟล์ MLX หรือ GGUF ขนาดโมเดลให้พอดีแรม และผลวัด MLX เทียบ Ollama บนเครื่องเดียวกัน", body)

    # ---------------- faq ----------------
    faq = [
        ("Local LLM (รัน AI ในเครื่อง) คืออะไร", "คือการโหลดโมเดล AI แบบเดียวกับที่อยู่เบื้องหลัง ChatGPT แต่ขนาดเล็กกว่า มาไว้ในคอมของคุณ แล้วคุยกับมันได้โดยไม่ต้องส่งข้อความขึ้นเน็ต ใช้โปรแกรมฟรีอย่าง Ollama หรือ LM Studio และต้องมีเครื่องที่หน่วยความจำพอ เช่น Mac แรม 16GB"),
        ("Ollama คืออะไร", "Ollama เป็นโปรแกรมฟรีแบบโอเพนซอร์ส (สัญญาอนุญาต MIT) สำหรับโหลดและรันโมเดล AI ในเครื่อง ข้างในใช้เอนจิน llama.cpp และบน Mac ใช้ MLX กับโมเดลรุ่นใหม่บางตัว ใช้ได้ทั้ง Mac, Windows และ Linux พิมพ์คำสั่งเดียวเช่น ollama run qwen3.5:4b ก็คุยได้ มีหน้าแชทและ API ให้โปรแกรมอื่นเรียกใช้"),
        ("รัน AI ในเครื่องฟรีจริงไหม", "โปรแกรม (Ollama, LM Studio) และโมเดลเปิดดาวน์โหลดฟรี ค่าใช้จ่ายมีแค่ค่าไฟ Mac mini M6 กินไฟสูงสุด " + str(pw) + " วัตต์ตามสเปกของ Apple ใช้เต็มที่วันละ 2 ชั่วโมงตกเดือนละราว " + f"{pw*2*30/1000*P['electricity_thb_per_kwh']:.0f}" + " บาท"),
        ("โมเดลในเครื่องเก่งเท่า ChatGPT ไหม", "ไม่เท่า โมเดลที่รันได้บนเครื่องแรม 16–24GB เก่งพอสำหรับร่างข้อความ สรุป แปลสั้น ๆ แต่ยังพลาดเรื่องคิดเลขและความรู้เฉพาะของไทย ดูผลโจทย์เลขและลอยกระทงที่หน้าผลวัดจริง"),
        ("แรม 8GB รันได้ไหม", "ได้ ใช้โมเดลขนาด 3–4B ซึ่งในการวัดของเราใช้หน่วยความจำ 2.6–4.1GB แต่ควรปิดโปรแกรมอื่นและอย่าคาดหวังคุณภาพเท่าโมเดลใหญ่"),
        ("ต้องมีเน็ตไหม", "ต้องมีแค่ตอนดาวน์โหลดโปรแกรมและโมเดล หลังจากนั้นใช้แบบออฟไลน์ได้ทั้งหมด"),
        ("ข้อมูลที่พิมพ์ส่งออกนอกเครื่องไหม", "ไม่ส่ง ถ้าใช้โมเดลที่โหลดมาไว้ในเครื่อง ข้อยกเว้นคือ Ollama มีโมเดลแบบคลาวด์ (ชื่อลงท้ายด้วย :cloud) และฟีเจอร์ค้นเว็บ ซึ่งส่งข้อความไปเซิร์ฟเวอร์ภายนอก ถ้างานเป็นความลับให้ใช้เฉพาะโมเดลที่ดาวน์โหลดแล้ว และดูด้วย ollama ps ว่ารันในเครื่อง"),
        ("ใช้ทำงานบริษัทได้ไหม", "Ollama และ LM Studio ใช้ฟรี แต่ละโมเดลมีสัญญาอนุญาตของตัวเอง (เช่น Apache 2.0 ของ Qwen, ข้อตกลงของ Gemma และ Llama) ควรอ่านของโมเดลที่เลือกก่อนใช้เชิงพาณิชย์"),
        ("gpt-oss 20B รันบนแรม 16GB ได้ไหม", gptoss_line() or "ไม่แนะนำ ต้องใช้หน่วยความจำ 24GB ขึ้นไป"),
        ("Mac M1/M2 รุ่นเก่ายังคุ้มไหม", "คุ้มถ้ามีอยู่แล้ว แต่ขึ้นกับรุ่นย่อย ชิป M2 Pro ของเรา (แบนด์วิดท์หน่วยความจำ 200 GB/s) ทำความเร็วใกล้หรือดีกว่า Mac mini M6 รุ่นใหม่ (170 GB/s) ในการทดสอบมาตรฐาน ส่วน M1 หรือ M2 รุ่นธรรมดา (68–100 GB/s) จะตอบช้ากว่าราวครึ่งหนึ่ง ความจุแรมตัดสินว่าโมเดลใหญ่แค่ไหนลงได้ ส่วนแบนด์วิดท์ตัดสินว่าตอบเร็วแค่ไหน รุ่นชิปใหม่กว่าไม่ได้แปลว่าเร็วกว่าเสมอ"),
        ("การ์ดจอ AMD ใช้ได้ไหม", "Ollama และ LM Studio รองรับการ์ด AMD บางรุ่น แต่โปรแกรมด้าน AI ส่วนใหญ่ยังรองรับ NVIDIA ดีกว่า เราไม่มีการ์ด AMD จึงยังไม่ได้วัด"),
        ("ทำไม RTX 5060 Ti ราคาแพงกว่าตอนเปิดตัวมาก", "ปี 2569 ชิปหน่วยความจำขาดตลาด ราคาการ์ดจอและแรมขึ้นแรงทั้งตลาด เราอัปเดตราคาในเว็บเป็นระยะจากร้านจริง"),
    ]
    body = "<h1>คำถามที่พบบ่อย: รัน AI ในเครื่องตัวเอง</h1>" + "".join(f"<h2>{e(q)}</h2><p>{e(a)}</p>" for q, a in faq)
    page("/faq/", "คำถามที่พบบ่อย: รัน AI ในเครื่อง ฟรีไหม แรม 8GB ได้ไหม ต้องมีเน็ตไหม",
         "ตอบคำถามที่คนถามบ่อยเรื่องรัน LLM ในเครื่อง ค่าใช้จ่าย แรมขั้นต่ำ ความเป็นส่วนตัว การใช้งานบริษัท การ์ด AMD ราคาการ์ดจอปี 2569", body,
         jsonld=[{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}])

    # ---------------- about ----------------
    body = f"""
<h1>เกี่ยวกับเว็บนี้และวิธีวัด</h1>
<p class="read">เว็บนี้ทำโดยนักพัฒนาอิสระชาวไทยหนึ่งคน เราอยากรู้เองว่าการรัน AI ในเครื่องคุ้มไหม เลยวัดแล้วเปิดผลให้ดูทั้งหมด</p>
<h2>สิ่งที่เราวัดเอง</h2>
<p>ความเร็ว หน่วยความจำ และคำตอบภาษาไทยของทุกโมเดลในหน้า <a href="/benchmark/">ผลวัดจริง</a> วัดบน MacBook Pro M2 Pro แรม 16GB สคริปต์และข้อมูลดิบอยู่ที่ <a href="https://github.com/saranpol/localai-th" rel="noopener">GitHub</a></p>
<h2>สิ่งที่เราอ้างอิง</h2>
<p>ความเร็วของการ์ดจอ NVIDIA และ Mac รุ่นที่เราไม่มี มาจากตารางของชุมชน llama.cpp ส่วนกำลังไฟมาจากสเปกของ Apple และ NVIDIA (เรายังวัดไฟเองได้ไม่สะอาด) ทุกตารางมีลิงก์ที่มากำกับ เราไม่แต่งตัวเลขขึ้นเอง</p>
<h2>ราคาและลิงก์</h2>
<p>{e(DISC)} ราคาในเว็บอ่านจากหน้าร้านจริงและอัปเดตเป็นระยะ (ครั้งล่าสุด {thai_date(P['checked'])}) ราคาที่ร้านอาจเปลี่ยนก่อนเราอัปเดต ให้เชื่อราคาที่หน้าร้าน</p>
<h2>การใช้ AI ในการทำเว็บ</h2>
<p>เราใช้ AI ช่วยเขียนสคริปต์วัดผลและเรียบเรียงข้อความ ตัวเลขทุกตัวมาจากการวัดหรือแหล่งที่ลิงก์ไว้</p>
"""
    page("/about/", "เกี่ยวกับเว็บ รัน AI เอง: วิธีวัด แหล่งอ้างอิง และการเปิดเผยลิงก์พันธมิตร",
         "เราวัดอะไรเอง อ้างอิงอะไร ราคามาจากไหน และลิงก์ affiliate ทำงานอย่างไร", body)
