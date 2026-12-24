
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

import random
def prep_cut(c):
    """Clean cut-out edges: shrink 1px, feather slightly (removes halo)."""
    a=c.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    c=c.copy(); c.putalpha(a); return c

def light_wrap(base,c,x,y,strength=0.45):
    """Let the background glow bleed onto the subject's edges so she sits in the scene."""
    a=c.getchannel('A'); inner=a.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(6))
    edge=Image.eval(Image.merge('L',[a]), lambda v:v)
    edge=Image.composite(Image.new('L',a.size,0),a,inner)
    edge=edge.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*strength))
    bgcrop=base.crop((x,y,x+c.width,y+c.height)).filter(ImageFilter.GaussianBlur(22))
    bgcrop.putalpha(edge); return bgcrop

def bokeh(base,w,h,dark,seed):
    rnd=random.Random(seed); o=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    cols=[(255,214,140),(255,226,170),(228,0,132),(156,204,48)] if dark else [(232,196,120),(228,0,132),(214,178,90)]
    for _ in range(46):
        side=rnd.choice([0,1]); x=rnd.uniform(0,0.30)*w if side==0 else rnd.uniform(0.70,1)*w
        y=rnd.uniform(0.62,0.98)*h; r=rnd.uniform(8,30); col=rnd.choice(cols); a=rnd.randint(40,110 if dark else 70)
        d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=col+(a,))
    o=o.filter(ImageFilter.GaussianBlur(3*S)); base.alpha_composite(o)

def bottom_fade(base,w,h,y0,color,amax):
    g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for yy in range(int(y0*S),h*S):
        t=(yy-y0*S)/((h-y0)*S); d.line([(0,yy),(w*S,yy)],fill=color+(int(amax*t**1.4),))
    base.alpha_composite(g)

def story(key,st):
    w,h=1080,1920
    if st['bg']:
        base=cover(os.path.join(HERE,st['bg']+'_story.png'),w,h)
        grad(base,'top',250 if st['dark'] else 245,820,st['ov'])
        cut=Image.open(os.path.join(HERE,'agnes_cut.png')).convert('RGBA')
        c=cut.crop((0,0,cut.width,1215)); c=prep_cut(c.crop(c.getbbox()))
        H=1400; sc=H*S/c.height; c=c.resize((round(c.width*sc),round(c.height*sc)),Image.LANCZOS)
        x=round(540*S-c.width/2); y=round(h*S-c.height)
        if st['glow']:
            a=Image.new('L',base.size,0); a.paste(c.getchannel('A'),(x,y))
            a=a.filter(ImageFilter.GaussianBlur(60*S)).point(lambda v:int(v*st['glow'][3]/255))
            base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,st['glow'][i]) for i in range(3)]+[a]))
        a=Image.new('L',base.size,0); a.paste(c.getchannel('A'),(x+round(12*S),y+round(6*S)))
        a=a.filter(ImageFilter.GaussianBlur(18*S)).point(lambda v:int(v*(0.45 if st['dark'] else 0.22)))
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[a]))
        lw=light_wrap(base,c,x,y,0.5 if st['dark'] else 0.3)
        base.alpha_composite(c,(x,y)); base.alpha_composite(lw,(x,y))
        bokeh(base,w,h,st['dark'],hash(key)%1000)
        bottom_fade(base,w,h,1500,st['ov'],235 if st['dark'] else 225)
        top_box=(90,95,990,500); name_y=1740
    else:
        base=Image.new('RGBA',(w*S,h*S),(255,255,255,255))
        # soft blush wash
        radial=Image.new('L',(w,h),0); ImageDraw.Draw(radial).ellipse([-200,1000,1280,2300],fill=60)
        radial=radial.filter(ImageFilter.GaussianBlur(120)).resize(base.size)
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,c_) for c_ in (248,226,238)]+[radial]))
        ph=Image.open(os.path.join(HERE,'agnes.jpg')).convert('RGBA').crop((100,0,920,1280))
        pw=860; sc=pw*S/ph.width; ph=ph.resize((round(ph.width*sc),round(ph.height*sc)),Image.LANCZOS)
        px=round((w*S-ph.width)/2); py=round((h-60)*S-ph.height)
        # dark fade inside panel bottom for the name
        g=Image.new('RGBA',ph.size,(0,0,0,0)); d=ImageDraw.Draw(g); n=int(300*S)
        for i in range(n): d.line([(0,ph.height-n+i),(ph.width,ph.height-n+i)],fill=(42,15,36,int(220*(i/n)**1.3)))
        ph.alpha_composite(g)
        rad=40*S
        m=Image.new('L',ph.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,ph.width,ph.height],radius=rad,fill=255)
        sh=Image.new('L',base.size,0); sh.paste(m,(px+round(10*S),py+round(14*S))); sh=sh.filter(ImageFilter.GaussianBlur(22*S)).point(lambda v:int(v*0.30))
        base.alpha_composite(Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[sh]))
        base.paste(ph,(px,py),m)
        dd=ImageDraw.Draw(base)
        dd.rounded_rectangle([px,py,px+ph.width,py+ph.height],radius=rad,outline=GOLD,width=round(3*S))
        o=round(12*S); dd.rounded_rectangle([px-o,py-o,px+ph.width+o,py+ph.height+o],radius=rad+o,outline=GOLD+(0,),width=1)
        dd.rounded_rectangle([px-o,py-o,px+ph.width+o,py+ph.height+o],radius=rad+o,outline=(214,178,90),width=round(1.2*S))
        top_box=(90,70,990,py/S-36); name_y=(py+ph.height)/S-120
        st=dict(st); st['name']=GOLDL
    frame(base,w,h,*st['frame'])
    return base,top_box,name_y,st
def build(key,st,kind):
    if kind=='square':
        base,box,align=square(key,st)
        its=items(st,'sq'); txt=Image.new('RGBA',base.size,(0,0,0,0))
        k,y=bp.stack(base,txt,its,box,align,st['dark'])
        if st['dark']: bp.shadowed(base,txt,170,6)
        else: base.alpha_composite(txt)
    else:
        base,box,name_y,st2=story(key,st)
        m=1.22
        top=st['head']('st')+[T('& HAPPY NEW YEAR 2027','pop-sb',24*m,st['sub'],mt=26*m,tr=3*m), DIV(st['div'],mt=20*m),
             T(WISH,'pop-m',26*m,st['wish'],mt=16*m,lh=1.45)]
        txt=Image.new('RGBA',base.size,(0,0,0,0))
        k,y=bp.stack(base,txt,top,box,'center',st['dark'])
        namecol= st2['name'] if not st2['dark'] and st2['bg'] is None else (st['name'] if st['dark'] else st['name'])
        nm=[T(NAME,'pf-i-b',58,namecol,v=True), dict(t='divider',color=GOLD if (st['dark'] or st['bg'] is None) else st['div'],mt=14)]
        stack_box=(90,name_y-60,990,name_y+70)
        bp.stack(base,txt,nm,stack_box,'center',True)
        if st['dark'] or st['bg'] is None: bp.shadowed(base,txt,150 if st['dark'] else 60,6)
        else: base.alpha_composite(txt)
    w,h=base.size[0]//S,base.size[1]//S
    name=f"agnes-card-{key}-{'square-1080x1080' if kind=='square' else 'whatsapp-status-1080x1920'}"
    os.makedirs(OUT,exist_ok=True); rgb=base.convert('RGB')
    rgb.resize((w,h),Image.LANCZOS).save(os.path.join(OUT,name+'.jpg'),quality=95)
    return name,k

if __name__=='__main__':
    only=sys.argv[1] if len(sys.argv)>1 else None
    for key,st in STY.items():
        for kind in ('square','story'):
            if only and kind!=only: continue
            print(*build(key,st,kind))
