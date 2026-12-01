#!/bin/zsh
set -e
cd "$(dirname "$0")/.."
python3 scripts/donnees_demo.py topup --send
