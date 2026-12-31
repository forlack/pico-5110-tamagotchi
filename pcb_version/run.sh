#!/bin/sh
# rebuild everything and run every check (about 45 s)
cd "$(dirname "$0")"; P=~/.local/venvs/cad/bin/python
$P case.py | tail -1 || exit 1
{ python3 board.py | tail -1; ./drc.sh 2>/dev/null; } > renders/board.txt 2>&1 &
$P -u check.py > renders/check.txt 2>&1 & wait
cat renders/board.txt; grep -E "HIT|checks,|Error|assert" renders/check.txt; rm -rf __pycache__
