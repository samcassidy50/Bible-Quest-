# Re-rolled frames (first tries in try1/: a swoosh the guide lacks, fangs, shadows, clouds for sparks).
d=art/foe-wip/wind-wisp-qwen
q() { CELL=512 START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 $2 7 "$(cat $d/$4)"; }
q 1 1 0 prompt-plain.txt
q 1 3 5 prompt-plain.txt
q 3 1 3 prompt-puffs-flat.txt
q 3 1 6 prompt-puffs-flat.txt
q 3 1 7 prompt-sparks.txt
