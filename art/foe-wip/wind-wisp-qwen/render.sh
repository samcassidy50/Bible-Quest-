# Every wind wisp frame but idle 0. Run from the repo root with ComfyUI up.
d=art/foe-wip/wind-wisp-qwen
q() { CELL=512 START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 $2 7 "$(cat $d/$4)"; }
q 1 8 0 prompt-attack.txt
q 2 1 0 prompt-hurt0.txt
q 2 1 1 prompt-hurt1.txt
q 2 1 2 prompt-hurt2.txt
q 3 5 3 prompt-puffs.txt
# hurt 4 and death 1-3 repeat earlier frames (SHEETS['wind-wisp'])
cp $d/hurt-1.png $d/hurt-3.png
for i in 0 1 2; do cp $d/hurt-$i.png $d/death-$i.png; done
