from PIL import Image, ImageDraw, ImageFont
import glob
fp=(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*Bold.ttf',recursive=True))[0]
F=lambda n: ImageFont.truetype(fp,n)
LV=[('1','Chunky pixels','(what you have now)','p1','clean'),('2','Fine pixels','(2x finer)','p2','clean'),('3','Very fine pixels','(3x finer)','p3','clean'),('4','Smooth','(no pixels)','p8','clean'),('5','Extra soft','(rounded, thin lines)','p8','soft')]
FN=[('6','Realistic glass','(smooth + glow, metal lead)','p8','real'),('7','Storybook painting','(smooth + painted, gold frame)','p8','story')]
def card(d,s,i,u):
    im=Image.open(f'{d}/{s}-{i}.png'); k=1 if d=='p1' else int(d[1]); n=im.width/k; W,H=round(im.width/k*u),round(im.height/k*u)
    return im.resize((W,H),Image.NEAREST if d in('p1','p2','p3') else Image.LANCZOS)
def sheet(cols,cards,u,out,top=130,fs=34):
    cw,ch=118*u+30,164*u+30; sh=Image.new('RGB',(cw*len(cols)+30,ch*len(cards)+top+20),'#2b2a35'); d=ImageDraw.Draw(sh)
    for c,(n,a,b,dr,s) in enumerate(cols):
        x=30+c*cw; d.text((x,22),f'{n}. {a}',font=F(fs),fill='#ffd447'); d.text((x,22+fs+12),b,font=F(int(fs*.68)),fill='#e6e2f0')
        for r,i in enumerate(cards):
            t=card(dr,s,i,u); sh.paste(t,(x+(118*u-t.width)//2,top+r*ch+(164*u-t.height)//2),t)
    sh.save(out); print(out,sh.size)
sheet(LV,[4],6,'smooth-lion.png',150,46); sheet(LV+FN,[1,2,3,4,5],3,'smooth-all.png',110,24)
