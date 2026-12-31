# Re-rolled frames: run from the repo root after render.sh.
d=art/foe-wip/surf-wisp-qwen
q() { CELL=512 START=$2 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 1 7 "$(cat $d/$3)"; }
q 1 1 prompt-plain.txt
q 1 3 prompt-plain.txt
q 1 4 prompt-plain.txt
q 1 5 prompt-plain.txt
q 2 3 prompt-hurt4.txt
q 3 5 prompt-drops.txt
cp $d/hurt-3.png $d/death-1.png
q 1 0 prompt-plain.txt
q 2 3 prompt-hurt4.txt
q 3 5 prompt-round.txt
cp $d/hurt-3.png $d/death-1.png
# Attack 6: the ball leaves the body (render-fix's attack-5.png kept as try1/attack-5-joined.png).
CELL=1024 python scripts/art/comfy/gen_qwen_edit.py $d/try1/attack-5-joined.png $d/free 0 1 7 "$(cat $d/prompt-free.txt)"
C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe $d/free_ball.py
