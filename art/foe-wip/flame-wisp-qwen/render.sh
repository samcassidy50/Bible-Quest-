# Flame wisp frames: run from the repo root.
d=art/foe-wip/flame-wisp-qwen
q() { CELL=512 NOTES=$d/notes.json START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 $2 7 "$(cat $d/$4)"; }
q 2 4 0 prompt-hurt.txt
q 3 1 2 prompt-smoke-body.txt
q 3 1 3 prompt-smoke-body.txt
q 3 2 4 prompt-smoke.txt
