#!/bin/sh
# Download the four tau2-bench result files used here (MIT license).
set -e
mkdir -p "$(dirname "$0")/../data/raw"
cd "$(dirname "$0")/../data/raw"
commit=$(cat ../SOURCE_COMMIT)
base="https://raw.githubusercontent.com/sierra-research/tau2-bench/$commit/data/tau2/results/final"
for model in claude-3-7-sonnet-20250219 gpt-4.1-2025-04-14; do
  for domain in airline retail; do
    f="${model}_${domain}_default_gpt-4.1-2025-04-14_4trials.json"
    curl -sfL -o "$f" "$base/$f"
  done
done
