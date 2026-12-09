#!/bin/zsh
# Round 2 (9 Dec): official Ollama builds of Thai models, same harness as round 1.
cd "$(dirname "$0")"
for m in scb10x/typhoon2.5-qwen3-4b scb10x/typhoon2.1-gemma3-12b iapp/chinda-qwen3-4b; do
  echo "== pull $m"; ollama pull $m > /dev/null 2>&1; echo "rc=$?"
  echo "== bench $m"; HEAVY_GB=9 ~/.config/aitoldyou/bin/heavy other -- python3 bench.py "$m" 2>&1 | tail -3
done
ollama stop $(ollama ps | awk 'NR>1{print $1}') 2>/dev/null
echo ROUND2_DONE
