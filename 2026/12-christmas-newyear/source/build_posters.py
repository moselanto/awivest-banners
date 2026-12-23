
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
    if kind=='gv':
        f=ImageFont.truetype(os.path.join(FONTS,'GreatVibes-Regular.ttf'),px); _fc[key]=f; return f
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
    if t=='pills': return len(pill_rows(el,k,maxw))*(44*k)+ (len(pill_rows(el,k,maxw))-1)*10*k
    if t=='pillars': return pillars_h(el,k,maxw)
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
        f,tr,h,pad,gap=pill_metrics(k)
        for row in pill_rows(el,k,maxw):
            ws=[tw(p,f,tr)+2*pad for p in row]; total=sum(ws)+gap*(len(ws)-1)
            x= x0 if align=='left' else x0+(maxw-total)/2
            for p,w in zip(row,ws):
                if el.get('fill'): d.rounded_rectangle([x*S,y*S,(x+w)*S,(y+h)*S],radius=h*S/2,fill=el['fill'])
                d.rounded_rectangle([x*S,y*S,(x+w)*S,(y+h)*S],radius=h*S/2,outline=el['color'],width=round(2*S))
                dtext(d,x+pad,y+(h-lh(f))/2+1*k,p,f,el.get('text_color',el['color']),tr); x+=w+gap
            y+=h+10*k
        return
    if t=='pillars':
        n=len(el['items']); cw=maxw/n; fn=font('pf-i-b',30*k); fl=font('pop-sb',13*k); ft=font('pop-sb',18.5*k)
        H=pillars_h(el,k,maxw)
        if el.get('panel'):
            d.rounded_rectangle([(x0-6*k)*S,(y-14*k)*S,(x0+maxw+6*k)*S,(y+H+10*k)*S],radius=16*k*S,fill=el['panel'],outline=(255,255,255,90),width=max(1,round(1.2*S)))
        for i,(num,lab,title) in enumerate(el['items']):
            cx=x0+i*cw; pad=12*k
            if i: d.line([(cx*S,(y+4*k)*S),(cx*S,(y+H-4*k)*S)],fill=el['rule'],width=max(1,round(1.2*S)))
            def cen(txt,f,tr=0): return cx+(cw-tw(txt,f,tr))/2
            yy=y
            dtext(d,cen(num,fn),yy,num,fn,el['num']); yy+=lh(fn)*0.95
            dtext(d,cen(lab,fl,2),yy,lab,fl,el['label'],2); yy+=lh(fl)+4*k
            for ln in wrap(title,ft,cw-2*pad):
                dtext(d,cen(ln,ft),yy,ln,ft,el['title']); yy+=lh(ft)*1.05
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

def pill_metrics(k):
    return font('pop-sb',16.5*k), 2.4*k, 44*k, 20*k, 10*k

def pill_rows(el,k,maxw):
    f,tr,h,pad,gap=pill_metrics(k); rows=[[]]; cur=0
    for p in el['items']:
        w=tw(p,f,tr)+2*pad
        if rows[-1] and cur+gap+w>maxw: rows.append([]); cur=0
        cur+= (gap if rows[-1] else 0)+w; rows[-1].append(p)
    return rows

def pillars_h(el,k,maxw):
    n=len(el['items']); cw=maxw/n; fn=font('pf-i-b',30*k); fl=font('pop-sb',13*k); ft=font('pop-sb',18.5*k)
    mx=max(len(wrap(t,ft,cw-24*k)) for _,_,t in el['items'])
    return lh(fn)*0.95+lh(fl)+4*k+mx*lh(ft)*1.05

def stack(base, txt, items, box, align, dark):
    x0,y0,x1,y1=box; maxw=x1-x0; k=1.0
    while True:
        gaps=sum(el.get('mt',0)*k for el in items)
        H=sum(measure(el,k,maxw) for el in items)+gaps
        wide_ok=all(tw(ln, *(lambda f:(f,el.get('tr',0)))(font(el['font'],el['size']*k)))<=maxw+0.5
                    for el in items if el['t'] in('text',) for ln in el_lines(el,k,maxw)[1])
        if (H<=y1-y0 and wide_ok) or k<0.5: break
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
def cover(path, shift=0):
    im=Image.open(path).convert('RGB'); s=max(W*S/im.width, W*S/im.height)
    im=im.resize((math.ceil(im.width*s),math.ceil(im.height*s)),Image.LANCZOS)
    l=(im.width-W*S)//2; t=(im.height-W*S)//2
    im=im.crop((l,t,l+W*S,t+W*S)).convert('RGBA')
    if not shift: return im
    out=Image.new('RGBA',im.size,AUB+(255,)); out.paste(im,(round(shift*S),0))
    edge=Image.new('RGBA',(round(shift*S)+60*S,im.size[1]),(0,0,0,0)); return out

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
    lab=font('pop-sb',14); val=font('pop-sb',22)
    items=[('CALL US',PHONE),('VISIT US',WEB),('EMAIL US',EMAIL)]
    for i,(l,v) in enumerate(items):
        cx=i*360
        if i: d.line([(cx*S,(FY+25)*S),(cx*S,(FY+90)*S)],fill=(215,215,215),width=S)
        ic=cx+58; cy=FY+57
        d.ellipse([(ic-21)*S,(cy-21)*S,(ic+21)*S,(cy+21)*S],fill=BERRY)
        d.ellipse([(ic-6)*S,(cy-6)*S,(ic+6)*S,(cy+6)*S],fill=LIME)
        dtext(d,cx+96,FY+24,l,lab,BERRY,2)
        dtext(d,cx+96,FY+46,v,val,CHAR)

def shadowed(base, txt, strength=200, blur=7):
    a=txt.getchannel('A').filter(ImageFilter.GaussianBlur(blur*S/2))
    a=a.point(lambda v:int(v*strength/255))
    sh=Image.merge('RGBA',[Image.new('L',base.size,0)]*3+[a])
    base.alpha_composite(sh,(0,round(2*S))); base.alpha_composite(txt)

# ---------- shared copy blocks ----------
def E(text,color,mt=0,size=19): return dict(t='eyebrow',text=text,font='pop-sb',size=size,tr=3.2,color=color,mt=mt)
def T(text,fnt,size,color,mt=0,lh=1.0,tr=0,colors=None): return dict(t='text',text=text,font=fnt,size=size,color=color,mt=mt,lh=lh,tr=tr,colors=colors)
def B(text,color,mt=0,size=25,fnt='pop-m'): return dict(t='text',text=text,font=fnt,size=size,color=color,mt=mt,lh=1.42)
LOGO_W=dict(t='logo',file='awi-logo-white-text.png',h=96)
LOGO_B=dict(t='logo',file='awi-logo-black-text.png',h=92)
MOTTO='Invest. Create Value. Build an Enduring Legacy.'
VALUES=['SERVICE','INTEGRITY','ACCOUNTABILITY']
PILLARS=[('01','PURPOSE','Invest with intent'),('02','MISSION','Grow and protect'),('03','VALUES','Integrity first'),('04','PHILOSOPHY','Think long term')]
def PIL(dark,mt=0): return dict(t='pillars',items=PILLARS,mt=mt,panel=(30,8,26,225) if dark else None,num=LIME if dark else MAGENTA,label=(235,225,235) if dark else PLUM,title=WHITE if dark else CHAR,rule=(255,255,255,110) if dark else (120,36,108))
XH='#MerryChristmas  #AWIVEST'
NH='#HappyNewYear2027  #AWIVEST'
PINK=(255,64,168)

DESIGNS = {
 '2026-12-christmas-01-gratitude': dict(bg='xmas1.png', shift=40, dark=True, align='left',
   overlays=[('left',255,720)], slashes=True, logo=(62,60,LOGO_W), box=(62,205,560,905), items=[
    E("SEASON'S GREETINGS",LIME),
    T('Merry','pf-i',92,LIME,mt=18),
    T('Christmas','pf-b',96,WHITE,mt=-8),
    T('Invest. Create Value.\nBuild an Enduring Legacy.','pop-sb',25,LIME,mt=14,lh=1.3),
    B('Thank you for a remarkable 2026. May your Christmas be filled with peace, joy and abundance.',WHITE,mt=14),
    dict(t='pills',items=VALUES,color=LIME,text_color=WHITE,mt=24),
    T(XH,'pop-sb',19,WHITE,mt=22)]),
 '2026-12-christmas-02-velvet-gold': dict(bg='xmas2.png', dark=True, align='center',
   overlays=[('radial',540,570,600,470,200)], logo=None, box=(120,200,960,912), items=[
    dict(LOGO_W, h=90),
    E('FROM ALL OF US AT AWIVEST',LIME,mt=26),
    T('Merry','pf-i',96,LIME,mt=12),
    T('Christmas','pf-b',112,WHITE,mt=-14),
    B('May this season bring warmth to your home and lasting value to every investment you make.',WHITE,mt=10,size=24),
    PIL(True,mt=34),
    T(XH,'pop-sb',19,GOLD,mt=22)]),
 '2026-12-christmas-03-family': dict(bg='xmas3.png', shift=95, dark=True, align='left',
   overlays=[('left',255,700)], logo=(62,60,LOGO_W), box=(62,205,540,905), items=[
    E('CELEBRATING TOGETHER',LIME),
    T('Merry','pf-i',92,LIME,mt=18),
    T('Christmas','pf-b',92,WHITE,mt=-8),
    T('Family is our first investment.','pf-i-b',32,WHITE,mt=14,lh=1.15),
    T('Love is the greatest return.','pf-i-b',32,LIME,lh=1.15),
    B('Wishing you and your loved ones a blessed Christmas as we build an enduring legacy together.',WHITE,mt=14,size=24),
    dict(t='cta',text='Build your legacy with us',mt=24),
    T(XH,'pop-sb',19,WHITE,mt=20)]),
 '2026-12-christmas-04-ivory-classic': dict(bg='xmas4.png', dark=False, align='center',
   overlays=[('radial_light',540,540,470,470,248)], frame=PLUM, logo=None, box=(270,62,810,915), items=[
    dict(LOGO_B, h=88),
    E("SEASON'S GREETINGS",PLUM,mt=40),
    T('Merry','pf-i',104,MAGENTA,mt=12),
    T('Christmas','pf-b',108,PLUM,mt=-14),
    dict(t='divider',color=LIME,mt=12),
    B('Thank you for investing your trust in us. Wishing you a joyful Christmas and a prosperous New Year.',CHAR,mt=12,size=24),
    T(MOTTO,'pf-i-b',25,MAGENTA,mt=16,lh=1.2),
    dict(t='pills',items=VALUES,color=PLUM,text_color=PLUM,mt=22),
    T(XH,'pop-sb',19,PLUM,mt=20)]),
 '2027-01-new-year-01-fireworks': dict(bg='ny1.png', dark=True, align='center',
   overlays=[('radial',540,430,600,440,205),('bottom',800,965,150)], logo=None, box=(110,56,970,845), items=[
    dict(LOGO_W, h=90),
    E('CHEERS TO A NEW CHAPTER',LIME,mt=32),
    T('Happy','pf-i',92,LIME,mt=8),
    T('New Year','pf-b',112,WHITE,mt=-14),
    dict(t='year',text='2027',font='pf-k',size=210,colors=[WHITE,WHITE,WHITE,PINK],tr=4,mt=-14),
    T(MOTTO,'pop-sb',28,WHITE,mt=4,lh=1.3),
    T(NH,'pop-sb',19,LIME,mt=16)]),
 '2027-01-new-year-02-vision': dict(bg='ny2.png', shift=40, dark=True, align='left',
   overlays=[('left',255,740)], slashes=True, logo=(62,60,LOGO_W), box=(62,205,580,905), items=[
    E('A NEW YEAR. A NEW VISION.',LIME),
    T('Happy','pf-i',90,LIME,mt=16),
    T('New Year\n2027','pf-b',94,WHITE,mt=-8,colors=[WHITE,PINK]),
    T('Invest with intent. Grow with purpose.','pop-sb',25,LIME,mt=12,lh=1.3),
    B('Collective capital, informed decisions and long-term thinking: unlocking opportunity across Africa.',WHITE,mt=12,size=24),
    dict(t='cta',text='Start investing with us',mt=22),
    T(NH,'pop-sb',19,WHITE,mt=20)]),
 '2027-01-new-year-03-cheers': dict(bg='ny3.png', shift=30, dark=True, align='left',
   overlays=[('left',245,760)], logo=(62,60,LOGO_W), box=(62,205,600,905), items=[
    E("HERE'S TO 2027",LIME),
    T('Cheers','pf-i',96,LIME,mt=16),
    T('to a Prosperous New Year','pf-b',78,WHITE,mt=-6,lh=1.02),
    T('Think long term.\nBuild an enduring legacy.','pf-i-b',30,WHITE,mt=16,lh=1.15),
    B('Wishing you good health, wise investments and lasting prosperity in the year ahead.',WHITE,mt=12,size=24),
    dict(t='pills',items=['VISION','GROWTH','LEGACY'],color=LIME,text_color=WHITE,mt=22),
    T(NH,'pop-sb',19,WHITE,mt=20)]),
 '2027-01-new-year-04-ivory-gold': dict(bg='ny4.png', dark=False, align='center',
   overlays=[('radial_light',540,520,520,500,250)], frame=PLUM, logo=None, box=(130,60,950,915), items=[
    dict(LOGO_B, h=88),
    E('WELCOME 2027',PLUM,mt=28),
    T('Happy','pf-i',92,MAGENTA,mt=6),
    T('New Year','pf-b',104,PLUM,mt=-14),
    dict(t='year',text='2027',font='pf-k',size=190,colors=[(MAGENTA,PLUM)]*4,tr=4,mt=-16),
    T(MOTTO,'pop-sb',25,CHAR,mt=0,lh=1.3),
    PIL(False,mt=20),
    T(NH,'pop-sb',19,PLUM,mt=18)]),
}

def build(name, cfg):
    base=cover(os.path.join(BG,cfg['bg']),cfg.get('shift',0))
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
