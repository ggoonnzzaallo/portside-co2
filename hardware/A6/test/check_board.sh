#!/bin/sh
# Run from the A6 folder with KIPY set to a Python that provides pcbnew.
set -eu
cd "$(dirname "$0")/.."
p=Portside-A6
cli=${KICAD_CLI:-kicad-cli}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/fab"
"$cli" sch erc --exit-code-violations -o "$tmp/erc.txt" "$p.kicad_sch"
"$cli" pcb drc --exit-code-violations --all-track-errors --refill-zones --schematic-parity -o "$tmp/drc.txt" "$p.kicad_pcb"
"$cli" pcb export gerbers -o "$tmp/fab/" -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts "$p.kicad_pcb"
"$cli" pcb export drill -o "$tmp/fab/" "$p.kicad_pcb"
"$cli" pcb export pos --format csv --units mm -o "$tmp/pos.csv" "$p.kicad_pcb"
"${KIPY:-python3}" test/pads.py
"${KIPY:-python3}" test/factory.py "$tmp"/fab/*gtp "$tmp/pos.csv"
if [ "$#" -gt 0 ]; then
    python3 -m zipfile -c "$1" "$tmp"/fab/*
fi
