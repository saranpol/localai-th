#!/bin/sh
for m in hf.co/typhoon-ai/typhoon2.5-qwen3-4b-gguf:Q4_K_M llama3.2:3b gemma4:e4b qwen3.5:4b qwen3:8b llama3.1:8b scb10x/llama3.1-typhoon2-8b-instruct qwen3.5:9b deepseek-r1:8b gemma4:12b qwen3:14b gpt-oss:20b; do
  echo "== $m $(date +%T)"; ollama pull "$m" 2>&1 | tail -1; echo "rc=$? $(date +%T)"
done
echo ALLDONE
