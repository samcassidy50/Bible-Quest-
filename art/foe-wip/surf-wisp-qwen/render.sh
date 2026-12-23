# Surf wisp frames: run from the repo root. death 0 and 1 repeat hurt 2 and 3.
d=art/foe-wip/surf-wisp-qwen
q() { CELL=512 NOTES=$d/notes.json START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 $2 7 "$(cat $d/$4)"; }
q 1 8 0 prompt-attack.txt
q 2 4 0 prompt.txt
q 3 4 2 prompt-drops.txt
