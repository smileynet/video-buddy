#!/bin/bash
# Ticket 71 full run. W holds layers/, surf/, the scripts and ../work/strandgade.fspy.
# U52 and U45 are Blender user folders holding the fSpy importer and Ucupaint.
# Usage: run_all.sh W U52 U45
set -u
W=$1 U52=$2 U45=$3
cd "$W"
SUB=card-floor-none-wall-proj,slab-fit-flat-fold-flat,slab-fit-flat-fold-flatlama,card-fit-proj-card-lama,slab-floor-none-wall-pad,card-floor-flat-fold-proj,slab-fit-proj-card-flat,card-fit-none-fold-flatlama
BLENDER_USER_RESOURCES=$U52 ~/.local/opt/blender-5.2.5-linux-x64/blender -b -P run_variants.py -- "$W" "$W/../work/strandgade.fspy" "$W/out52" all > run52.log 2>&1; echo "52 all exit $?"
BLENDER_USER_RESOURCES=$U52 ~/.local/opt/blender-5.2.5-linux-x64/blender -b -P run_variants.py -- "$W" "$W/../work/strandgade.fspy" "$W/out52" nm > run52nm.log 2>&1; echo "52 nm exit $?"
BLENDER_USER_RESOURCES=$U45 ~/.local/bin/blender -b -P run_variants.py -- "$W" "$W/../work/strandgade.fspy" "$W/out45" "$SUB" > run45.log 2>&1; echo "45 subset exit $?"
grep -c CONFIG_DONE run52.log run52nm.log run45.log
