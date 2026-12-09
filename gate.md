# Slop gate: localai.fa.fan (9 Dec 2026)

Rule: `paeverr/scripts/video/story/ENGINE.md` § slop gate. Two cold reviewers (subagents with no context):
- **B:** a beginner (a Thai office worker who doesn't code);
- **D:** a Thai developer, skeptical of affiliate sites.

Each compared every page with the top real Google result for its query. A page ships only if both say ours is more useful.

## 1. Who wants this (evidence)
- Thai searches exist and are served badly. "รัน AI ในเครื่อง", "ติดตั้ง ollama" and "สเปคคอม รัน AI" return shop blogs (comsiam, ihavecpu, speedcom) and generic guides.
- 22 Thai sites and 5 Thai YouTube channels cover the topic. None publishes its own speed numbers together with a Thai-quality test.
- "การ์ดจอ สำหรับ AI" and "Mac mini รัน LLM" had no strong Thai answer.

## 2. Slop test (any "yes" = don't ship)
1. Nothing learned without sound or captions? **No.** It's a text site with measured numbers.
2. Is the main appeal "a strange AI thing"? **No.** The appeal is a buying decision and a setup guide.
3. Forced comedy? **No.**
4. Could 20 of these be made by swapping one noun? **No.** Every number comes from our own run or a linked source, and the pages are not templated by product.
5. Would the owner be embarrassed? **No.** Measurements, raw outputs and scripts are public, and the disclosure is on every page.

## 3. Rounds

**Round 1, all 9 pages**

| Page | Reviewer B | Reviewer D |
|---|---|---|
| / | ours | ours |
| /benchmark/ | ours | ours |
| /thai-models/ | ours | ours, barely |
| /calculator/ | ours | ours |
| /budget/ | ours | tie |
| /mac-vs-pc/ | **theirs** | **theirs** |
| /install-ollama/ | ours | ours |
| /install-lm-studio/ | ours | ours |
| /faq/ | **theirs** | **theirs** |

Fixes made after round 1:
- **Footer claim:** it said every number was ours. It now names what we measured and what we cite.
- **Medians:** they took the upper of the two middle values. They are now true medians.
- **Math marks:** the regex marked any answer containing 2000 as correct. Every final answer was re-read; "fix" now means wrong first, then self-corrected.
- **Graders:** the site now says plainly that the graders are Claude, twice, blind.
- **Typhoon 2.5:** re-tested from the official Ollama build. Typhoon 2.1 12B and Chinda 4B were added. All 14 models were re-graded blind together.
- **Main table:** engine and quantization columns added.
- **Home page:** glossary, a plain-language table, and the verdict before the demo.
- **Budget tiers:** renamed to match the real totals.
- **Mac vs PC:** Mac mini RAM picker, bandwidth row, prompt-processing note.
- **FAQ:** "What is a local LLM" and "What is Ollama" added, plus the cloud-model privacy caveat.
- **Other claims corrected:** gpt-oss (likely swap), 30B memory size, M1/M2 (bandwidth), Linux install, model per RAM size in LM Studio.
- **Power:** no clean reading was possible, so the site cites vendor specs and says why.

**Round 2, the 4 weak pages**

| Page | Reviewer B | Reviewer D |
|---|---|---|
| /mac-vs-pc/ | ours | ours |
| /faq/ | ours | ours |
| /thai-models/ | ours | ours |
| /budget/ | ours | **theirs, narrowly** (wants VRAM sizing, AMD, Intel and used options) |

Fixes made after round 2:
- Budget page: VRAM-by-model-size table, built from our measurements plus Ollama's file size for 30B.
- Budget page: a "not linked" list (used 3090, AMD, Intel Arc, laptop VRAM trap).
- Seven sentences reworded, unsupported or wrong (E4B memory, 24GB and 32GB claims, the cheapest-12GB claim, base M1/M2, 8GB memory range).
- Home page and Thai-models page now lead with the verdict.

**Round 3, /budget/ only (reviewer D)**

GATE_R3

## 4. Skip test
Round 2 asked both reviewers:
- "Would I leave this page within 3 seconds?": B said no on all 4 pages.
- "Would I send it to a friend or colleague?": B and D said yes on every page they rated "ours".

## 5. Known limits, stated on the site
- One machine (M2 Pro, 16GB), one run per prompt, other apps open.
- Mixed engines (MLX nvfp4 and llama.cpp Q4_K_M).
- The grader is an AI.
- Power was not measured.
- No NVIDIA card was measured; all GPU numbers are cited.
