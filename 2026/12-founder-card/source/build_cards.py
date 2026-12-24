
"""Dr. Agnes Odinga - Merry Christmas & Happy New Year 2027 digital cards (4 designs).
Run: python build_cards.py  -> ../exports/
Photo: source/agnes.jpg (original) and source/agnes_cut.png (background removed).
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE,'..','..','12-christmas-newyear','source'))
import build_posters as bp
from build_posters import MAGENTA,PLUM,LIME,CHAR,WHITE,S
OUT=os.path.join(HERE,'..','exports')
GOLD=(214,178,90); GOLDL=(240,215,150); AUB=(42,15,36)
MSG='Wishing you and your loved ones a joyful Christmas and a prosperous New Year filled with peace, love and new opportunities.'
NAME='Dr. Agnes Odinga'; ROLE='Founder & Chairlady, African Women Investors'

def cover(path,w,h):
    im=Image.open(path).convert('RGB'); s=max(w*S/im.width,h*S/im.height)
    im=im.resize((math.ceil(im.width*s),math.ceil(im.height*s)),Image.LANCZOS)
    l=(im.width-w*S)//2; t=(im.height-h*S)//2
    return im.crop((l,t,l+w*S,t+h*S)).convert('RGBA')

def place_cut(base, cut, crop_bottom, height, cx, bottom, shadow=True, glow=None):
    c=cut.crop((0,0,cut.width,crop_bottom)); bb=c.getbbox(); c=c.crop(bb)
    s=height*S/c.height; c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
    x=round(cx*S-c.width/2); y=round(bottom*S-c.height)
    if glow:
        g=Image.new('RGBA',base.size,(0,0,0,0)); a=Image.new('L',base.size,0); a.paste(c.getchannel('A'),(x,y))
        a=a.filter(ImageFilter.GaussianBlur(40*S)).point(lambda v:int(v*glow[3]/255))
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,glow[i]) for i in range(3)]+[a]))
    if shadow:
        a=Image.new('L',base.size,0); a.paste(c.getchannel('A'),(x+round(10*S),y+round(8*S)))
        a=a.filter(ImageFilter.GaussianBlur(14*S)).point(lambda v:int(v*0.35))
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[a]))
    base.alpha_composite(c,(x,y))

def fade_white(base, x0, x1):
    g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for x in range(int(x0*S), base.size[0]):
        if x< x1*S: a=int(255*(1-((x-x0*S)/((x1-x0)*S)))**1.3)
        else: a=0
        d.line([(x,0),(x,base.size[1])],fill=(255,255,255,a))
    d.rectangle([0,0,int(x0*S),base.size[1]],fill=(255,255,255,255)); base.alpha_composite(g)

def E(t,c,mt=0): return dict(t='eyebrow',text=t,font='pop-sb',size=19,tr=4,color=c,mt=mt)
def T(t,f,sz,c,mt=0,lh=1.0,tr=0): return dict(t='text',text=t,font=f,size=sz,color=c,mt=mt,lh=lh,tr=tr)
def LOGO(dark,h=78): return dict(t='logo',file='awi-logo-white-text.png' if dark else 'awi-logo-black-text.png',h=h,vcenter=True)
def SIGN(nc,rc,mt=30): return [T(NAME,'pop-b',30,nc,mt=mt), T(ROLE,'pop',19,rc,mt=4,lh=1.3), T('www.awivest.com','pop-sb',18,rc,mt=14)]

CARDS={
 'agnes-card-01-classic-white-square-1080': dict(w=1080,h=1080,bg='card_white.png',dark=False,
    photo=dict(mode='cut',crop=760,height=1000,cx=835,bottom=1080), box=(64,70,500,1015),
    items=[LOGO(False), E("SEASON'S GREETINGS",PLUM,mt=50), T('Merry\nChristmas','gv',140,MAGENTA,mt=8,lh=0.78),
           T('& HAPPY NEW YEAR 2027','pop-sb',25,LIME,mt=18,tr=3), dict(t='divider',color=PLUM,mt=18),
           T(MSG,'pop-m',23,CHAR,mt=14,lh=1.45)]+SIGN(PLUM,CHAR)),
 'agnes-card-02-plum-elegance-portrait-1080x1350': dict(w=1080,h=1350,bg='card_plum.png',dark=True,overlay=('left',245,640,AUB),
    photo=dict(mode='cut',crop=1280,height=1290,cx=790,bottom=1350,glow=(255,215,150,90)), box=(60,80,560,1290),
    items=[LOGO(True), E("SEASON'S GREETINGS",LIME,mt=56), T('Merry','pf-i',96,LIME,mt=14), T('Christmas','pf-b',92,WHITE,mt=-8),
           T('& HAPPY NEW YEAR 2027','pop-sb',24,GOLDL,mt=20,tr=3), dict(t='divider',color=GOLD,mt=18),
           T(MSG,'pop-m',24,WHITE,mt=14,lh=1.45)]+SIGN(WHITE,(235,220,235))),
 'agnes-card-03-black-gold-portrait-1080x1350': dict(w=1080,h=1350,bg='card_black.png',dark=True,overlay=('left',235,620,(0,0,0)),
    photo=dict(mode='cut',crop=1280,height=1290,cx=790,bottom=1350,glow=(255,205,120,80)), box=(60,80,560,1290),
    items=[LOGO(True), E("SEASON'S GREETINGS",GOLD,mt=56), T('Merry\nChristmas','gv',150,GOLDL,mt=8,lh=0.78),
           T('& HAPPY NEW YEAR 2027','pop-sb',24,WHITE,mt=18,tr=3), dict(t='divider',color=GOLD,mt=18),
           T(MSG,'pop-m',24,(240,232,215),mt=14,lh=1.45)]+SIGN(GOLDL,(230,220,200))),
 'agnes-card-04-signature-photo-square-1080': dict(w=1080,h=1080,bg=None,dark=False,
    photo=dict(mode='photo',crop=(110,0,870,1060)), box=(64,70,490,1015),
    items=[LOGO(False), E("SEASON'S GREETINGS",PLUM,mt=50), T('Merry','pf-i',92,MAGENTA,mt=14), T('Christmas','pf-b',88,PLUM,mt=-8),
           T('& HAPPY NEW YEAR 2027','pop-sb',24,LIME,mt=18,tr=3), dict(t='divider',color=MAGENTA,mt=18),
           T(MSG,'pop-m',23,CHAR,mt=14,lh=1.45)]+SIGN(PLUM,CHAR)),
}

def build(name,c):
    w,h=c['w'],c['h']
    if c['bg']: base=cover(os.path.join(HERE,c['bg']),w,h)
    else: base=Image.new('RGBA',(w*S,h*S),(255,255,255,255))
    ov=c.get('overlay')
    if ov: bp.grad_left(base,ov[1],ov[2],color=ov[3])
    p=c['photo']
    if p['mode']=='cut':
        cut=Image.open(os.path.join(HERE,'agnes_cut.png')).convert('RGBA')
        if not c['dark']:  # soft blush halo behind portrait on light card
            pass
        place_cut(base,cut,p['crop'],p['height'],p['cx'],p['bottom'],glow=p.get('glow'))
    else:
        ph=Image.open(os.path.join(HERE,'agnes.jpg')).convert('RGBA').crop(p['crop'])
        s=h*S/ph.height; ph=ph.resize((round(ph.width*s),round(ph.height*s)),Image.LANCZOS)
        x=w*S-ph.width; base.alpha_composite(ph,(x,0)); fade_white(base,x/S-5,x/S+230)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    k,y=bp.stack(base,txt,c['items'],c['box'],'left',c['dark'])
    if c['dark']: bp.shadowed(base,txt,160,6)
    else: base.alpha_composite(txt)
    os.makedirs(OUT,exist_ok=True); rgb=base.convert('RGB')
    rgb.resize((w,h),Image.LANCZOS).save(os.path.join(OUT,name+'.jpg'),quality=94)
    rgb.save(os.path.join(OUT,name+'@2x.png'),optimize=True)
    return k,y

if __name__=='__main__':
    for n,c in CARDS.items(): print(n,'scale %.2f end %.0f'%build(n,c))
