#!/bin/sh
# DRC with a summary, and renders of both sides (in renders/)
cd "$(dirname "$0")"; B=tamagotchi-carrier.kicad_pcb; mkdir -p renders
kicad-cli pcb drc --severity-all --format json -o renders/drc.json $B >/dev/null &
kicad-cli pcb render --side top --quality high --width 700 --height 1300 -o renders/screen-side.png $B >/dev/null &
kicad-cli pcb render --side bottom --quality high --width 700 --height 1300 -o renders/esp-side.png $B >/dev/null &
wait
python3 - <<'P'
import json, collections as c
d = json.load(open('renders/drc.json'))
print(c.Counter((v['type'], v['severity']) for v in d['violations']), 'unconnected', len(d['unconnected_items']))
for v in [v for v in d['violations'] if v['severity'] == 'error'][:12] + d['unconnected_items'][:8]:
    print(' ', v['type'], v['description'][:90], [(i['description'][:50], i['pos']) for i in v['items']])
P
