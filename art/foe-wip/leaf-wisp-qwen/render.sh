# Leaf wisp frames: run from the repo root.
d=art/foe-wip/leaf-wisp-qwen
q() { CELL=512 NOTES=$d/notes.json START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 $2 7 "$(cat $d/$4)"; }
q 1 4 0 prompt-attack.txt
q 2 4 0 prompt.txt
q 3 1 2 prompt-death-body.txt
q 3 3 3 prompt-leaves.txt
