# Storm wisp frames: run from the repo root. hurt 3 repeats hurt 1, and death 0 repeats hurt 2.
d=art/foe-wip/storm-wisp-qwen
q() { CELL=512 NOTES=$d/notes.json START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 $2 7 "$(cat $d/$4)"; }
CELL=1024 python scripts/art/comfy/gen_qwen_edit.py $d/idle-0.png $d/nobolt 0 1 7 "$(cat $d/prompt-nobolt.txt)"
q 1 8 0 prompt-attack.txt
q 2 3 0 prompt.txt
q 3 2 1 prompt.txt
q 3 3 3 prompt-smoke.txt
