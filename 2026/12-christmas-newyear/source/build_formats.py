
"""AWIVEST festive posters v3 - platform sizes.
WhatsApp Status 1080x1920 | Instagram 1080x1350 | Facebook 1200x630
Uses the same copy as build_simple.py (SIMPLE dict).  Run: python build_formats.py
"""
import os, sys, math
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import build_posters as bp
import build_simple as bs
S=bp.S
BG=os.path.join(HERE,'backgrounds','formats')
OUT=os.path.join(HERE,'..','exports','v3-simple','platforms')

FORMATS={
 'whatsapp-status-1080x1920': dict(w=1080,h=1920,bg='story',band=150,fs=22,grow=1.38),
 'instagram-1080x1350':       dict(w=1080,h=1350,bg='ig',band=118,fs=20,grow=1.1),
 'facebook-1200x630':         dict(w=1200,h=630,bg='fb',band=86,fs=15.5,grow=1.0),
}
KEY={'2026-12-christmas-simple-01-bells':'xmas1','2026-12-christmas-simple-02-flatlay':'xmas2','2026-12-christmas-simple-03-ornaments':'xmas3',
     '2026-12-christmas-simple-04-minimal':'xmas4','2027-01-new-year-simple-01-black-gold':'ny1','2027-01-new-year-simple-02-cheers':'ny2',
     '2027-01-new-year-simple-03-clock':'ny3','2027-01-new-year-simple-04-sparkle':'ny4'}
RIGHT_DECOR={'xmas2','ny2'}; CENTER={'xmas4'}
# top edge of the empty text area in portrait formats (fraction of height)
TOPFR={'xmas1':0.37,'xmas2':0.33,'xmas3':0.37,'xmas4':0.17,'ny1':0.37,'ny2':0.37,'ny3':0.35,'ny4':0.34}

def cover(path,w,h):
    im=Image.open(path).convert('RGB'); s=max(w*S/im.width,h*S/im.height)
    im=im.resize((math.ceil(im.width*s),math.ceil(im.height*s)),Image.LANCZOS)
    l=(im.width-w*S)//2; t=(im.height-h*S)//2
    return im.crop((l,t,l+w*S,t+h*S)).convert('RGBA')

def band(base,dark,w,h,bh,fs):
    d=ImageDraw.Draw(base); y0=h-bh
    bg=(0,0,0) if dark else (255,255,255); line=bs.GOLD if dark else bp.MAGENTA
    tc=(240,228,190) if dark else bp.CHAR; ibg=bs.GOLD if dark else bp.MAGENTA; ifg=(0,0,0) if dark else bp.WHITE
    acc=bs.GOLD if dark else bp.PLUM
    d.rectangle([0,y0*S,w*S,h*S],fill=bg); d.rectangle([0,y0*S,w*S,(y0+4)*S],fill=line)
    def row(items,y,fnt,col,ib):
        r=fs*0.8; widths=[2*r+fs*0.5+bp.tw(t,fnt) for _,t in items]; gap=fs*1.7
        total=sum(widths)+gap*(len(items)-1); x=(w-total)/2
        for (k,t),wd in zip(items,widths):
            bs.icon(d,k,x+r,y,r,ib,ifg); bp.dtext(d,x+2*r+fs*0.5,y-bp.lh(fnt)/2+1,t,fnt,col); x+=wd+gap
    row(bs.SOCIALS,y0+4+(bh-4)*0.33,bp.font('pop-m',fs),tc,ibg)
    row([('web',bs.WEB),('mail',bs.EMAIL)],y0+4+(bh-4)*0.72,bp.font('pop-sb',fs),acc,acc)

def box_for(k,f):
    w,h,bh=f['w'],f['h'],f['band']
    if f['bg']=='fb':
        if k in CENTER: return (260,34,940,h-bh-22)
        if k in RIGHT_DECOR: return (40,34,670,h-bh-22)
        return (545,34,1170,h-bh-22)
    top=int(h*TOPFR[k])+10
    return (80,top,w-80,h-bh-30)

def grow(items,m):
    out=[]
    for el in items:
        e=dict(el)
        for key in ('size','h','mt','tr'):
            if key in e and isinstance(e[key],(int,float)): e[key]=e[key]*m
        out.append(e)
    return out

def build(name,cfg,fname,f):
    k=KEY[name]; dark=cfg.get('dark',False)
    base=cover(os.path.join(BG,f"{k}_{f['bg']}.png"),f['w'],f['h'])
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    sc,y=bp.stack(base,txt,grow(cfg['items'],f.get('grow',1)),box_for(k,f),'center',dark)
    base.alpha_composite(txt); band(base,dark,f['w'],f['h'],f['band'],f['fs'])
    os.makedirs(OUT,exist_ok=True)
    out=os.path.join(OUT,f"{name}-{fname}.jpg")
    base.convert('RGB').resize((f['w'],f['h']),Image.LANCZOS).save(out,quality=94)
    return sc

if __name__=='__main__':
    for name,cfg in bs.SIMPLE.items():
        for fname,f in FORMATS.items():
            print(name,fname,'scale %.2f'%build(name,cfg,fname,f))
