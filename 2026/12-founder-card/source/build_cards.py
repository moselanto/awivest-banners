
"""Dr. Agnes Odinga - Merry Christmas & Happy New Year 2027 digital cards.
4 designs x 2 sizes: square 1080x1080 and WhatsApp Status 1080x1920.
Very simple: greeting, one short wish, signed "Dr. Agnes Odinga" (no logo).
Run: python build_cards.py  -> ../exports/
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE,'..','..','12-christmas-newyear','source'))
import build_posters as bp
from build_posters import MAGENTA,PLUM,LIME,CHAR,WHITE,S
OUT=os.path.join(HERE,'..','exports')
GOLD=(214,178,90); GOLDL=(240,215,150); AUB=(42,15,36); BLACK=(0,0,0)
NAME='Dr. Agnes Odinga'; WISH='Wishing you joy, peace and love this season.'

def T(t,f,sz,c,mt=0,lh=1.0,tr=0,v=False):
    d=dict(t='text',text=t,font=f,size=sz,color=c,mt=mt,lh=lh,tr=tr)
    if v: d['vcenter']=True
    return d
DIV=lambda c,mt=20: dict(t='divider',color=c,mt=mt)

def cover(path,w,h):
    im=Image.open(path).convert('RGB'); s=max(w*S/im.width,h*S/im.height)
    im=im.resize((math.ceil(im.width*s),math.ceil(im.height*s)),Image.LANCZOS)
    l=(im.width-w*S)//2; t=(im.height-h*S)//2
    return im.crop((l,t,l+w*S,t+h*S)).convert('RGBA')

def place_cut(base,crop_bottom,height,cx,bottom,glow=None):
    cut=Image.open(os.path.join(HERE,'agnes_cut.png')).convert('RGBA')
    c=cut.crop((0,0,cut.width,crop_bottom)); c=c.crop(c.getbbox())
    s=height*S/c.height; c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
    x=round(cx*S-c.width/2); y=round(bottom*S-c.height)
    if glow:
        a=Image.new('L',base.size,0); a.paste(c.getchannel('A'),(x,y))
        a=a.filter(ImageFilter.GaussianBlur(45*S)).point(lambda v:int(v*glow[3]/255))
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,glow[i]) for i in range(3)]+[a]))
    a=Image.new('L',base.size,0); a.paste(c.getchannel('A'),(x+round(10*S),y+round(8*S)))
    a=a.filter(ImageFilter.GaussianBlur(14*S)).point(lambda v:int(v*0.33))
    base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[a]))
    base.alpha_composite(c,(x,y))

def grad(base,direction,a0,extent,color):
    g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g); n=int(extent*S)
    for i in range(n):
        a=int(a0*(1-i/n)**1.5)
        if direction=='left': d.line([(i,0),(i,base.size[1])],fill=color+(a,))
        else: d.line([(0,i),(base.size[0],i)],fill=color+(a,))
    base.alpha_composite(g)

def frame(base,w,h,color,alpha):
    o=Image.new('RGBA',base.size,(0,0,0,0)); ImageDraw.Draw(o).rounded_rectangle([26*S,26*S,(w-26)*S,(h-26)*S],radius=20*S,outline=color+(alpha,),width=round(1.6*S))
    base.alpha_composite(o)

# ---- per-design styling ----
STY={
 '01-classic-white': dict(bg='card_white', dark=False, ov=(252,250,247), frame=(PLUM,110), glow=None,
     head=lambda s:[T('Merry\nChristmas' if s=='sq' else 'Merry Christmas','gv',150 if s=='sq' else 150,MAGENTA,lh=0.78,v=True)],
     sub=LIME, div=PLUM, wish=CHAR, name=PLUM),
 '02-plum-elegance': dict(bg='card_plum', dark=True, ov=AUB, frame=(GOLD,170), glow=(255,215,150,90),
     head=lambda s:[T('Merry','pf-i',104,LIME,v=True), T('Christmas','pf-b',100,WHITE,mt=-8)],
     sub=GOLDL, div=GOLD, wish=WHITE, name=GOLDL),
 '03-black-gold': dict(bg='card_black', dark=True, ov=BLACK, frame=(GOLD,170), glow=(255,205,120,80),
     head=lambda s:[T('Merry\nChristmas' if s=='sq' else 'Merry Christmas','gv',160 if s=='sq' else 150,GOLDL,lh=0.78,v=True)],
     sub=WHITE, div=GOLD, wish=(240,232,215), name=GOLDL),
 '04-signature-photo': dict(bg=None, dark=False, ov=(255,255,255), frame=(PLUM,110), glow=None,
     head=lambda s:[T('Merry','pf-i',100,MAGENTA,v=True), T('Christmas','pf-b',92,PLUM,mt=-8)],
     sub=LIME, div=MAGENTA, wish=CHAR, name=PLUM),
}
def items(st,s):
    m=1.0 if s=='sq' else 1.22
    return st['head'](s)+[T('& HAPPY NEW YEAR 2027','pop-sb',24*m,st['sub'],mt=26*m,tr=3*m), DIV(st['div'],mt=20*m),
            T(WISH,'pop-m',26*m,st['wish'],mt=16*m,lh=1.45), T(NAME,'pf-i-b',42*m,st['name'],mt=44*m)]

def square(key,st):
    w=h=1080
    if st['bg']:
        bg=os.path.join(HERE,st['bg']+('.png' if st['bg']=='card_white' else '_sq.png'))
        base=cover(bg,w,h)
        if st['dark']: grad(base,'left',245,640,st['ov'])
        place_cut(base,760,1000,835,1080,st['glow'])
    else:
        base=Image.new('RGBA',(w*S,h*S),(255,255,255,255))
        ph=Image.open(os.path.join(HERE,'agnes.jpg')).convert('RGBA').crop((110,0,870,1060))
        s=h*S/ph.height; ph=ph.resize((round(ph.width*s),round(ph.height*s)),Image.LANCZOS)
        x=w*S-ph.width; base.alpha_composite(ph,(x,0))
        g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g)
        for i in range(int(230*S)): d.line([(x+i,0),(x+i,base.size[1])],fill=(255,255,255,int(255*(1-i/(230*S))**1.3)))
        base.alpha_composite(g)
    frame(base,w,h,*st['frame'])
    return base,(72,60,480 if not st['bg'] else 500,1020),'left'

def story(key,st):
    w,h=1080,1920
    if st['bg']:
        base=cover(os.path.join(HERE,st['bg']+'_story.png'),w,h)
        grad(base,'top',250 if st['dark'] else 240,900,st['ov'])
        place_cut(base,1280,1190,540,1920,st['glow'])
        box=(90,120,990,720)
    else:
        base=Image.new('RGBA',(w*S,h*S),(255,255,255,255))
        ph=Image.open(os.path.join(HERE,'agnes.jpg')).convert('RGBA')
        pw=930; s=pw*S/ph.width; ph=ph.resize((round(ph.width*s),round(ph.height*s)),Image.LANCZOS)
        x=round((w*S-ph.width)/2); y=round((h-70)*S-ph.height)
        m=Image.new('L',ph.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,ph.width,ph.height],radius=28*S,fill=255)
        sh=Image.new('L',base.size,0); sh.paste(m,(x+round(8*S),y+round(10*S))); sh=sh.filter(ImageFilter.GaussianBlur(16*S)).point(lambda v:int(v*0.25))
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[sh]))
        base.paste(ph,(x,y),m)
        ImageDraw.Draw(base).rounded_rectangle([x,y,x+ph.width,y+ph.height],radius=28*S,outline=GOLD,width=round(2*S))
        box=(90,90,990,y/S-30)
    frame(base,w,h,*st['frame'])
    return base,box,'center'

def build(key,st,kind):
    base,box,align=(square if kind=='square' else story)(key,st)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    k,y=bp.stack(base,txt,items(st,'sq' if kind=='square' else 'st'),box,align,st['dark'])
    if st['dark']: bp.shadowed(base,txt,170,6)
    else: base.alpha_composite(txt)
    w,h=base.size[0]//S,base.size[1]//S
    name=f"agnes-card-{key}-{'square-1080x1080' if kind=='square' else 'whatsapp-status-1080x1920'}"
    os.makedirs(OUT,exist_ok=True); rgb=base.convert('RGB')
    rgb.resize((w,h),Image.LANCZOS).save(os.path.join(OUT,name+'.jpg'),quality=94)
    return name,k

if __name__=='__main__':
    for key,st in STY.items():
        for kind in ('square','story'): print(*build(key,st,kind))
