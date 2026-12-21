
"""AWIVEST festive poster builder - Christmas 2026 & New Year 2027.
Edit the copy in DESIGNS below and run:  python build_posters.py
Requires: Pillow, fonts in ../../../brand/fonts (Playfair Display, Poppins - Google Fonts, OFL).
"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FONTS = os.path.join(ROOT, 'brand', 'fonts')
LOGOS = os.path.join(ROOT, 'brand', 'logos')
BG = os.path.join(HERE, 'backgrounds')
OUT = os.path.join(HERE, '..', 'exports')

S = 2                      # render scale: 1080 design units -> 2160 px
W = 1080
FY = 965                   # footer top
MAGENTA=(228,0,132); PLUM=(120,36,108); LIME=(156,204,48); AUB=(42,15,36)
BERRY=(181,46,122); WHITE=(255,255,255); CHAR=(26,26,26); GOLD=(212,175,55)
PHONE, WEB, EMAIL = '+254 748 475 347', 'www.awivest.com', 'info@awivest.com'

_fc = {}
def font(kind, size):
    key=(kind, round(size*S))
    if key in _fc: return _fc[key]
    px=round(size*S)
    if kind.startswith('pf-i'):
        f=ImageFont.truetype(os.path.join(FONTS,'PlayfairDisplay-Italic[wght].ttf'),px)
        f.set_variation_by_name({'pf-i':'Italic','pf-i-sb':'SemiBold Italic','pf-i-b':'Bold Italic'}[kind])
    elif kind.startswith('pf'):
        f=ImageFont.truetype(os.path.join(FONTS,'PlayfairDisplay[wght].ttf'),px)
        f.set_variation_by_name({'pf':'Regular','pf-b':'Bold','pf-xb':'ExtraBold','pf-k':'Black'}[kind])
    else:
        f=ImageFont.truetype(os.path.join(FONTS,{'pop':'Poppins-Regular.ttf','pop-m':'Poppins-Medium.ttf','pop-sb':'Poppins-SemiBold.ttf','pop-b':'Poppins-Bold.ttf'}[kind]),px)
    _fc[key]=f; return f

def tw(text, f, tr=0):
    if not tr: return f.getlength(text)/S
    return sum(f.getlength(c) for c in text)/S + tr*(len(text)-1)

def dtext(d, x, y, text, f, fill, tr=0):
    """draw text with top-left at design coords (x, y) using ascender as top"""
    if not tr:
        d.text((x*S, y*S), text, font=f, fill=fill, anchor='la'); return
    cx=x*S
    for c in text:
        d.text((cx, y*S), c, font=f, fill=fill, anchor='la'); cx += f.getlength(c)+tr*S

def wrap(text, f, maxw, tr=0):
    lines=[]
    for para in text.split('\n'):
        cur=''
        for w in para.split():
            t=(cur+' '+w).strip()
            if tw(t,f,tr)<=maxw or not cur: cur=t
            else: lines.append(cur); cur=w
        lines.append(cur)
    return lines

def lh(f):  # line box height in design units
    a,de=f.getmetrics(); return (a+de)/S

# ---------- element measurement / rendering ----------
def el_lines(el, k, maxw):
    f=font(el['font'], el['size']*k)
    return f, wrap(el['text'], f, maxw, el.get('tr',0))

def measure(el, k, maxw):
    t=el['t']
    if t=='space': return el['h']*k
    if t=='logo': return el['h']*min(1,k*1.05)
    if t in ('text','eyebrow'):
        f,lines=el_lines(el,k,maxw); return len(lines)*lh(f)*el.get('lh',1.0)
    if t=='pills': return 40*k
    if t=='cta': return 52*k
    if t=='divider': return 24*k
    if t=='year':
        f=font(el['font'], el['size']*k); return lh(f)*0.92
    raise ValueError(t)

def render(base, d, el, k, x0, maxw, y, align, dark):
    t=el['t']
    if t=='space': return
    if t=='logo':
        lg=Image.open(os.path.join(LOGOS, el['file'])).convert('RGBA'); lg=lg.crop(lg.getbbox())
        h=el['h']*min(1,k*1.05); w=lg.width*h/lg.height
        lg=lg.resize((round(w*S),round(h*S)),Image.LANCZOS)
        x = x0 if align=='left' else x0+(maxw-w)/2
        base.alpha_composite(lg,(round(x*S),round(y*S))); return
    if t in ('text','eyebrow'):
        f,lines=el_lines(el,k,maxw); tr=el.get('tr',0); L=lh(f)*el.get('lh',1.0)
        cols=el.get('colors')
        for i,ln in enumerate(lines):
            w=tw(ln,f,tr); x= x0 if align=='left' else x0+(maxw-w)/2
            col = cols[i] if cols and i<len(cols) else el['color']
            if t=='eyebrow':
                rl=40*k; gap=14*k; ycen=y+i*L+L*0.52
                if align=='left':
                    d.line([(x*S,ycen*S),((x+rl)*S,ycen*S)],fill=el['color'],width=round(2*S)); x+=rl+gap
                else:
                    d.line([((x-gap-rl)*S,ycen*S),((x-gap)*S,ycen*S)],fill=el['color'],width=round(2*S))
                    d.line([((x+w+gap)*S,ycen*S),((x+w+gap+rl)*S,ycen*S)],fill=el['color'],width=round(2*S))
            dtext(d,x,y+i*L,ln,f,col,tr)
        return
    if t=='pills':
        f=font('pop-sb',14.5*k); tr=2.2*k; h=40*k; pad=20*k; gap=12*k
        ws=[tw(p,f,tr)+2*pad for p in el['items']]; total=sum(ws)+gap*(len(ws)-1)
        x= x0 if align=='left' else x0+(maxw-total)/2
        for p,w in zip(el['items'],ws):
            d.rounded_rectangle([x*S,y*S,(x+w)*S,(y+h)*S],radius=h*S/2,outline=el['color'],width=round(2*S))
            th=lh(f); dtext(d,x+pad,y+(h-th)/2+1*k,p,f,el.get('text_color',el['color']),tr); x+=w+gap
        return
    if t=='cta':
        f=font('pop-sb',19*k); h=52*k; pad=26*k; label=el['text']; aw=18*k; ag=12*k
        w=tw(label,f)+ag+aw+2*pad; x= x0 if align=='left' else x0+(maxw-w)/2
        d.rounded_rectangle([x*S,y*S,(x+w)*S,(y+h)*S],radius=h*S/2,fill=el.get('fill',BERRY))
        dtext(d,x+pad,y+(h-lh(f))/2+1*k,label,f,WHITE)
        ax=x+pad+tw(label,f)+ag; ay=y+h/2; lw=round(2.2*S)
        d.line([(ax*S,ay*S),((ax+aw)*S,ay*S)],fill=WHITE,width=lw)
        d.line([((ax+aw-7*k)*S,(ay-6*k)*S),((ax+aw)*S,ay*S),((ax+aw-7*k)*S,(ay+6*k)*S)],fill=WHITE,width=lw,joint='curve'); return
    if t=='divider':
        c=el['color']; cx= x0+ (maxw/2 if align=='center' else 60*k); cy=y+12*k; L=90*k
        d.line([((cx-L-14*k)*S,cy*S),((cx-14*k)*S,cy*S)],fill=c,width=round(1.5*S))
        d.line([((cx+14*k)*S,cy*S),((cx+L+14*k)*S,cy*S)],fill=c,width=round(1.5*S))
        r=7*k; d.polygon([((cx)*S,(cy-r)*S),((cx+r)*S,cy*S),(cx*S,(cy+r)*S),((cx-r)*S,cy*S)],fill=c); return
    if t=='year':
        f=font(el['font'],el['size']*k); txt=el['text']; tr=el.get('tr',0)
        w=tw(txt,f,tr); x= x0 if align=='left' else x0+(maxw-w)/2
        cx=x
        for i,ch in enumerate(txt):
            col=el['colors'][i]
            m=Image.new('L',base.size,0); ImageDraw.Draw(m).text((cx*S,y*S-lh(f)*0.06*S),ch,font=f,fill=255,anchor='la')
            if isinstance(col,tuple) and len(col)==2 and isinstance(col[0],tuple):
                g=Image.new('RGBA',base.size); gd=ImageDraw.Draw(g); c1,c2=col
                top=int(y*S); bot=int((y+lh(f))*S)
                for yy in range(top,bot):
                    tt=(yy-top)/max(1,bot-top); gd.line([(0,yy),(base.size[0],yy)],fill=tuple(int(c1[j]+(c2[j]-c1[j])*tt) for j in range(3))+(255,))
                base.paste(g,(0,0),m)
            else:
                base.paste(Image.new('RGBA',base.size,col+(255,)),(0,0),m)
            cx+=f.getlength(ch)/S+tr
        return

def stack(base, txt, items, box, align, dark):
    x0,y0,x1,y1=box; maxw=x1-x0; k=1.0
    while True:
        gaps=sum(el.get('mt',0)*k for el in items)
        H=sum(measure(el,k,maxw) for el in items)+gaps
        wide_ok=all(tw(ln, *(lambda f:(f,el.get('tr',0)))(font(el['font'],el['size']*k)))<=maxw+0.5
                    for el in items if el['t'] in('text',) for ln in el_lines(el,k,maxw)[1])
        if H<=y1-y0 or k<0.5: break
        k-=0.02
    y= y0 if not items[0].get('vcenter') else y0+(y1-y0-H)/2
    d=ImageDraw.Draw(txt)
    for el in items:
        y+=el.get('mt',0)*k
        target = base if el['t'] in ('logo','year') else txt
        render(target if el['t']!='year' else txt, ImageDraw.Draw(target if el['t']!='year' else txt), el,k,x0,maxw,y,align,dark)
        y+=measure(el,k,maxw)
    return k, y

# ---------- backgrounds & chrome ----------
def cover(path):
    im=Image.open(path).convert('RGB'); s=max(W*S/im.width, W*S/im.height)
    im=im.resize((math.ceil(im.width*s),math.ceil(im.height*s)),Image.LANCZOS)
    l=(im.width-W*S)//2; t=(im.height-W*S)//2
    return im.crop((l,t,l+W*S,t+W*S)).convert('RGBA')

def grad_left(base, a0, x1, color=AUB, ease=1.6):
    g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for x in range(0,int(x1*S)):
        a=int(a0*(1-(x/(x1*S)))**(1/ease)); d.line([(x,0),(x,base.size[1])],fill=color+(a,))
    base.alpha_composite(g)

def radial(base, cx, cy, rx, ry, a0, color=AUB):
    m=Image.new('L',(W,W),0); d=ImageDraw.Draw(m)
    steps=60
    for i in range(steps):
        t=i/steps; d.ellipse([cx-rx*(1-t),cy-ry*(1-t),cx+rx*(1-t),cy+ry*(1-t)],fill=int(a0*(t**0.7)))
    m=m.filter(ImageFilter.GaussianBlur(25)).resize(base.size,Image.LANCZOS)
    base.alpha_composite(Image.merge('RGBA',[*[Image.new('L',base.size,c) for c in color],m]))

def grad_bottom(base, y0, y1, a1, color=AUB):
    g=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for y in range(int(y0*S),int(y1*S)):
        a=int(a1*((y-y0*S)/((y1-y0)*S))); d.line([(0,y),(base.size[0],y)],fill=color+(a,))
    base.alpha_composite(g)

def frame(base, color, alpha=230):
    o=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    d.rounded_rectangle([30*S,30*S,1050*S,928*S],radius=22*S,outline=color+(alpha,),width=round(2*S))
    base.alpha_composite(o)

def slashes(base):
    o=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    P=lambda pts:[(x*S,y*S) for x,y in pts]
    d.polygon(P([(760,965),(1010,780),(1040,780),(790,965)]),fill=MAGENTA+(170,))
    d.polygon(P([(840,965),(1080,815),(1080,850),(885,965)]),fill=LIME+(220,))
    base.alpha_composite(o)

def footer(base):
    d=ImageDraw.Draw(base)
    d.rectangle([0,(FY-6)*S,W*S,FY*S],fill=MAGENTA)
    d.rectangle([0,FY*S,W*S,W*S],fill=(255,255,255))
    lab=font('pop-sb',12.5); val=font('pop-sb',19.5)
    items=[('CALL US',PHONE),('VISIT US',WEB),('EMAIL US',EMAIL)]
    for i,(l,v) in enumerate(items):
        cx=i*360
        if i: d.line([(cx*S,(FY+25)*S),(cx*S,(FY+90)*S)],fill=(215,215,215),width=S)
        ic=cx+62; cy=FY+57
        d.ellipse([(ic-21)*S,(cy-21)*S,(ic+21)*S,(cy+21)*S],fill=BERRY)
        d.ellipse([(ic-6)*S,(cy-6)*S,(ic+6)*S,(cy+6)*S],fill=LIME)
        dtext(d,cx+98,FY+30,l,lab,BERRY,1.8)
        dtext(d,cx+98,FY+50,v,val,CHAR)

def shadowed(base, txt, strength=150, blur=6):
    a=txt.getchannel('A').filter(ImageFilter.GaussianBlur(blur*S/2))
    a=a.point(lambda v:int(v*strength/255))
    sh=Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[a])
    base.alpha_composite(sh,(0,round(2*S))); base.alpha_composite(txt)

# ---------- shared copy blocks ----------
def E(text,color,mt=0): return dict(t='eyebrow',text=text,font='pop-sb',size=17,tr=3.4,color=color,mt=mt)
def T(text,fnt,size,color,mt=0,lh=1.0,tr=0,colors=None): return dict(t='text',text=text,font=fnt,size=size,color=color,mt=mt,lh=lh,tr=tr,colors=colors)
def B(text,color,mt=0,size=21): return dict(t='text',text=text,font='pop',size=size,color=color,mt=mt,lh=1.45)
LOGO_W=dict(t='logo',file='awi-logo-white-text.png',h=92)
LOGO_B=dict(t='logo',file='awi-logo-black-text.png',h=92)
SOFT=(236,232,238)
XH='#MerryChristmas   #SeasonsGreetings   #AWIVEST'
NH='#HappyNewYear2027   #AWIVEST'

DESIGNS = {
 '2026-12-christmas-01-gratitude': dict(bg='xmas1.png', dark=True, align='left',
   overlays=[('left',250,660)], slashes=True, logo=(62,62,LOGO_W), box=(62,215,540,900), items=[
    E("SEASON'S GREETINGS",LIME),
    T('Merry','pf-i',86,LIME,mt=22),
    T('Christmas','pf-b',88,WHITE,mt=-6),
    T('Grateful for the journey we share.','pop-sb',23,LIME,mt=16,lh=1.3),
    B('To our members, investors and partners: thank you for a remarkable 2026. May your Christmas overflow with peace, joy and abundance.',SOFT,mt=16),
    dict(t='pills',items=['GRATITUDE','UNITY','GROWTH'],color=LIME,text_color=WHITE,mt=26),
    T(XH,'pop-m',16,WHITE,mt=26)]),
 '2026-12-christmas-02-velvet-gold': dict(bg='xmas2.png', dark=True, align='center',
   overlays=[('radial',540,560,560,420,150)], logo=None, box=(170,215,910,900), items=[
    dict(LOGO_W, h=86),
    E('FROM ALL OF US AT AWIVEST',LIME,mt=34),
    T('Merry','pf-i',92,LIME,mt=18),
    T('Christmas','pf-b',104,WHITE,mt=-10),
    dict(t='divider',color=GOLD,mt=14),
    B('May the light of this season bring warmth to your home and lasting prosperity to every investment you make.',SOFT,mt=18,size=21),
    T('& A PROSPEROUS NEW YEAR 2027','pop-sb',19,GOLD,mt=20,tr=3),
    T('#MerryChristmas   #AWIVEST','pop-m',16,WHITE,mt=22)]),
 '2026-12-christmas-03-family': dict(bg='xmas3.png', dark=True, align='left',
   overlays=[('left',252,640)], logo=(62,62,LOGO_W), box=(62,215,500,900), items=[
    E('CELEBRATING TOGETHER',LIME),
    T('Merry','pf-i',86,LIME,mt=22),
    T('Christmas','pf-b',84,WHITE,mt=-6),
    T('Family is our first investment.','pf-i-sb',29,WHITE,mt=16,lh=1.15),
    T('Love is the greatest return.','pf-i-sb',29,LIME,lh=1.15),
    B('Wishing you and your loved ones a blessed Christmas filled with laughter, love and togetherness.',SOFT,mt=16),
    dict(t='cta',text='Celebrate with AWIVEST',mt=26),
    T(XH,'pop-m',16,WHITE,mt=24)]),
 '2026-12-christmas-04-ivory-classic': dict(bg='xmas4.png', dark=False, align='center',
   overlays=[('radial_light',540,560,430,420,235)], frame=PLUM, logo=None, box=(290,70,790,915), items=[
    dict(LOGO_B, h=84),
    E("SEASON'S GREETINGS",PLUM,mt=70),
    T('Merry','pf-i',104,MAGENTA,mt=20),
    T('Christmas','pf-b',104,PLUM,mt=-12),
    dict(t='divider',color=LIME,mt=18),
    B('Thank you for investing your trust in us. Wishing you a joyful Christmas and a prosperous New Year.',CHAR,mt=22,size=21),
    dict(t='pills',items=['JOY','PEACE','PROSPERITY'],color=PLUM,text_color=PLUM,mt=32),
    T('#MerryChristmas   #AWIVEST','pop-m',16,PLUM,mt=30)]),
 '2027-01-new-year-01-fireworks': dict(bg='ny1.png', dark=True, align='center',
   overlays=[('radial',540,420,540,400,175),('bottom',820,965,120)], logo=None, box=(150,58,930,820), items=[
    dict(LOGO_W, h=86),
    E('CHEERS TO A NEW CHAPTER',LIME,mt=40),
    T('Happy','pf-i',88,LIME,mt=14),
    T('New Year','pf-b',100,WHITE,mt=-12),
    dict(t='year',text='2027',font='pf-k',size=200,colors=[WHITE,WHITE,WHITE,(255,40,160)],tr=4,mt=-6),
    T('New goals. New growth. New opportunities.','pop-m',23,WHITE,mt=4),
    T(NH,'pop-m',16,LIME,mt=20)]),
 '2027-01-new-year-02-vision': dict(bg='ny2.png', dark=True, align='left',
   overlays=[('left',248,700)], slashes=True, logo=(62,62,LOGO_W), box=(62,215,560,900), items=[
    E('A NEW YEAR. A NEW VISION.',LIME),
    T('Happy','pf-i',86,LIME,mt=22),
    T('New Year\n2027','pf-b',88,WHITE,mt=-6,colors=[WHITE,(255,72,170)]),
    T('Invest in your vision. Grow with purpose.','pop-sb',23,LIME,mt=16,lh=1.3),
    B('Thank you for building wealth with us. Here is to bold goals, smart investments and shared prosperity in 2027.',SOFT,mt=14),
    dict(t='cta',text='Start investing with us',mt=26),
    T(NH,'pop-m',16,WHITE,mt=24)]),
 '2027-01-new-year-03-cheers': dict(bg='ny3.png', dark=True, align='left',
   overlays=[('left',225,700)], logo=(62,62,LOGO_W), box=(62,215,600,900), items=[
    E("HERE'S TO 2027",LIME),
    T('Cheers','pf-i',90,LIME,mt=22),
    T('to a Prosperous New Year','pf-b',72,WHITE,mt=-4,lh=1.02),
    T('Together, we rise. Together, we grow.','pf-i-sb',28,WHITE,mt=18),
    B('May 2027 bring you good health, financial freedom and the courage to pursue every dream.',SOFT,mt=12),
    dict(t='pills',items=['VISION','GROWTH','PROSPERITY'],color=LIME,text_color=WHITE,mt=26),
    T(NH,'pop-m',16,WHITE,mt=24)]),
 '2027-01-new-year-04-ivory-gold': dict(bg='ny4.png', dark=False, align='center',
   overlays=[('radial_light',540,500,480,450,235)], frame=PLUM, logo=None, box=(200,62,880,915), items=[
    dict(LOGO_B, h=84),
    E('WELCOME 2027',PLUM,mt=40),
    T('Happy','pf-i',88,MAGENTA,mt=12),
    T('New Year','pf-b',96,PLUM,mt=-12),
    dict(t='year',text='2027',font='pf-k',size=190,colors=[(MAGENTA,PLUM)]*4,tr=4,mt=-10),
    B('Wishing you a year of new opportunities, wise investments and abundant blessings.',CHAR,mt=4,size=20),
    dict(t='pills',items=['VISION','GROWTH','PROSPERITY'],color=PLUM,text_color=PLUM,mt=22),
    T(NH,'pop-m',16,PLUM,mt=18)]),
}

def build(name, cfg):
    base=cover(os.path.join(BG,cfg['bg']))
    for ov in cfg.get('overlays',[]):
        if ov[0]=='left': grad_left(base,ov[1],ov[2])
        elif ov[0]=='radial': radial(base,*ov[1:])
        elif ov[0]=='radial_light': radial(base,*ov[1:],color=(252,250,246))
        elif ov[0]=='bottom': grad_bottom(base,*ov[1:])
    if cfg.get('slashes'): slashes(base)
    frame(base, cfg.get('frame',WHITE), 230 if cfg['dark'] else 200)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    if cfg['logo']:
        x,y,el=cfg['logo']; render(base,ImageDraw.Draw(base),el,1,x,400,y,'left',cfg['dark'])
    k,yend=stack(base,txt,cfg['items'],cfg['box'],cfg['align'],cfg['dark'])
    if cfg['dark']: shadowed(base,txt)
    else: base.alpha_composite(txt)
    footer(base)
    os.makedirs(OUT,exist_ok=True)
    rgb=base.convert('RGB')
    rgb.save(os.path.join(OUT,name+'-square-2160.png'),optimize=True)
    rgb.resize((1080,1080),Image.LANCZOS).save(os.path.join(OUT,name+'-square-1080.jpg'),quality=92)
    return k,yend

if __name__=='__main__':
    for n,c in DESIGNS.items():
        k,y=build(n,c); print(f'{n}: text scale {k:.2f}, text ends at y={y:.0f} (box bottom {c["box"][3]})')
