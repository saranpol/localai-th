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

**Round 3 and 4**

Round 3 ran on two queries. "สเปคคอม รัน AI" compared /budget/ with comsiam.com/ai-pc-spec-guide, and "การ์ดจอ สำหรับ AI" compared a new /gpu/ page with phirawatgeek.com/articles/vram-guide-local-ai. The /gpu/ page was split out of /budget/ because that query wants a card guide.

| Page | Reviewer B | Reviewer D |
|---|---|---|
| /budget/ | ours | ours |
| /gpu/ (first version) | ours | **theirs** (no plain-Thai terms, no laptop VRAM, no 70B, no Q4/Q8, no bandwidth rule, few cards) |

**Fixes made to /gpu/**
- Added a plain-Thai glossary.
- Added a Q4/Q6/Q8 size table.
- Added a bandwidth ÷ file-size rule, checked against our own llama-bench run (75%) and five community card results (66–85%).
- Added 70B and multi-GPU guidance and a laptop VRAM table.
- Added rows for the 4060 Ti 16GB, 4070/5070 and 9070 XT, plus a bandwidth column.
- Replaced the PSU wattage with NVIDIA's per-card figures.
- Labeled the 5090 price as the top AORUS listing.

**Fixes made to /budget/:** the Mac vs GPU comparisons now name their shared source and benchmark.

**Round 4, /gpu/ only (fresh reviewer D):** **ours.** "B tells me what fits; A tells me what to buy." D would send it to a dev friend.

**Fixes made after round 4:**
- **gpt-oss 20B:** the row is now hedged and says it spilled on our Mac.
- **MoE claim:** the sentence now cites our 0.2 tok/s result.
- **12GB:** the page now says a 12GB card fits a 14B model at Q4, tight.
- **Thai characters per token:** corrected to 0.8–3.
- **MacBook price comparison:** the unsourced claim is gone.

**Final result: all 11 pages passed with both reviewers.** /gpu/ passed reviewer B in round 3 and reviewer D in round 4.

**Remaining weakness (reviewer D):** we never ran a model on a graphics card ourselves. Every card figure is cited, and there are no prompt-processing or long-context VRAM numbers. **Next measurement to add if the site grows.**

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
