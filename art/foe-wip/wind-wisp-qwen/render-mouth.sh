# Edits of single frames (inputs kept in try1/*-edit-in.png): fangs, and shadows under the wisp.
d=art/foe-wip/wind-wisp-qwen
e() { mkdir -p $d/edit/$1 && cp $d/$1.png $d/try1/$1-edit-in.png && CELL=1024 python scripts/art/comfy/gen_qwen_edit.py $d/try1/$1-edit-in.png $d/edit/$1 0 1 7 "$(cat $d/$2)" && cp $d/edit/$1/idle-0.png $d/$1.png; }
for f in attack-0 attack-5 attack-6 attack-7; do e $f prompt-mouth.txt; done
e death-3 prompt-shadow.txt
e death-6 prompt-shadow.txt
