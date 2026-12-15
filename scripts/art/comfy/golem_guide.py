"""Crude side-on boulder-golem silhouette (facing left) used as the img2img guide for a side-view golem."""
import sys
from PIL import Image, ImageDraw
im = Image.new("RGB", (1024, 1024), (157, 157, 162))
d = ImageDraw.Draw(im)
def b(x0, y0, x1, y1, c=(110, 112, 116)):
    d.ellipse((x0, y0, x1, y1), fill=c, outline=(40, 42, 40), width=6)
b(700, 380, 840, 520, (95, 97, 101))     # far shoulder
b(740, 500, 850, 680, (95, 97, 101))     # far upper arm hanging down behind
b(730, 650, 850, 790, (95, 97, 101))     # far forearm
b(720, 770, 850, 860, (95, 97, 101))     # far fist
b(560, 330, 800, 600)            # back hump
b(420, 400, 700, 700)            # torso
b(380, 280, 520, 420, (125, 128, 132))   # head thrust forward
b(300, 430, 430, 560)            # near shoulder
b(220, 540, 340, 700)            # forearm reaching forward
b(180, 660, 300, 780)            # fist
b(470, 690, 600, 850)            # front thigh
b(430, 820, 590, 900)            # front foot
b(620, 680, 760, 840)            # rear thigh
b(640, 810, 800, 900)            # rear foot
im.save(sys.argv[1])
