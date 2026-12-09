#!/bin/sh
# bench each model as soon as its pull has finished (pull.log prints rc= after each)
for m in gemma4:e4b qwen3.5:4b qwen3:8b llama3.1:8b scb10x/llama3.1-typhoon2-8b-instruct qwen3.5:9b deepseek-r1:8b gemma4:12b qwen3:14b gpt-oss:20b; do
  until grep -A2 "^== $m " pull.log | grep -q '^rc='; do sleep 20; done
  HEAVY_GB=6 ~/.config/aitoldyou/bin/heavy other -- python3 bench.py "$m"
done
HEAVY_GB=6 ~/.config/aitoldyou/bin/heavy other -- python3 bench.py gemma4:e4b
echo BENCHDONE
