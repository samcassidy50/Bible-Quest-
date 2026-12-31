# Re-rolled frames: run from the repo root after render.sh.
d=art/foe-wip/leaf-wisp-qwen
q() { CELL=512 NOTES=$d/notes.json START=$3 python scripts/art/comfy/gen_qwen_edit.py $d/guide.png $d $1 1 $2 "$(cat $d/$4)"; }
q 1 7 3 prompt-attack.txt
q 2 11 1 prompt-hurt1.txt
q 3 7 2 prompt-death-body.txt
# death 5: C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe $d/match_blobs.py $d/guide.png 3 5 <first death-5 render> $d/death-5.png
