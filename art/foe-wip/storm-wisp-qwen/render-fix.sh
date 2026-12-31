# Re-rolled frames (Qwen drew cartoon lightning icons): run from the repo root after render.sh.
d=art/foe-wip/storm-wisp-qwen
q() { CELL=512 NOTES=$d/notes.json START=$2 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 1 7 "$(cat $d/$3)"; }
q 1 2 prompt-attack-strict.txt
q 3 1 prompt-strict.txt
q 3 2 prompt-strict.txt
# these four without notes, and with prompts that never say "lightning"
q() { CELL=512 START=$2 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 1 7 "$(cat $d/$3)"; }
q 1 7 prompt-plain.txt
q 2 2 prompt-plain.txt
q 3 4 prompt-puffs.txt
q 3 5 prompt-puffs.txt
CELL=1024 python scripts/art/comfy/gen_qwen_edit.py $d/idle-0.png $d/nobolt 0 1 7 "$(cat $d/prompt-nobolt.txt)"
cp $d/hurt-2.png $d/death-0.png
cp $d/hurt-1.png $d/hurt-3.png
