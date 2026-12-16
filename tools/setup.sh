#!/bin/bash
# Recreates the folder layout the engine expects (hard-coded /home/claude paths).
set -e
R=$(cd "$(dirname "$0")" && pwd)
mkdir -p /home/claude/reel /home/claude/v1 /home/claude/v3 /home/claude/engine
cp "$R/engine/make.py" /home/claude/reel/make.py
cp "$R/engine/v1.py" /home/claude/v1/v1.py
cp "$R/engine/hero.py" /home/claude/engine/hero.py
pip install --break-system-packages -q pycairo pillow numpy 2>/dev/null || true
echo "engine ready"
