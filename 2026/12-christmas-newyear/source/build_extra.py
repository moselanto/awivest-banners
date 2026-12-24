"""AWIVEST Christmas - Hanging Ornaments (simple-03): extra platform sizes.
LinkedIn 1200x1200 | Facebook/Instagram square 1080x1080 | X (Twitter) 1600x900.  Run: python build_extra.py"""
import os, sys, math
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import build_formats as bf
bp,bs,S=bf.bp,bf.bs,bf.S
NAME='2026-12-christmas-simple-03-ornaments'; K='xmas3'
def cover_top(path,w,h,off=0):
    im=Image.open(path).convert('RGB'); s=max(w*S/im.width,h*S/im.height)
    im=im.resize((math.ceil(im.width*s),math.ceil(im.height*s)),Image.LANCZOS)
    l=(im.width-w*S)//2
    return im.crop((l,off*S,l+w*S,(off+h)*S)).convert('RGBA')
EXTRA={
 'linkedin-1200x1200': dict(w=1200,h=1200,src='ig',band=118,fs=20,grow=1.0,box=(90,500,1110,1050),top=True,off=150),
 'facebook-instagram-square-1080x1080': dict(w=1080,h=1080,src='ig',band=106,fs=18,grow=0.9,box=(80,450,1000,945),top=True,off=135),
 'x-1600x900':         dict(w=1600,h=900,src='fb',band=110,fs=20,grow=1.3,box=(740,50,1550,760),top=False),
}
def build(fname,f):
    cfg=bs.SIMPLE[NAME]; p=os.path.join(bf.BG,f"{K}_{f['src']}.png")
    base=cover_top(p,f['w'],f['h'],f.get('off',0)) if f['top'] else bf.cover(p,f['w'],f['h'])
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    sc,_=bp.stack(base,txt,bf.grow(cfg['items'],f['grow']),f['box'],'center',False)
    base.alpha_composite(txt); bf.band(base,False,f['w'],f['h'],f['band'],f['fs'])
    out=os.path.join(bf.OUT,f"{NAME}-{fname}.jpg")
    base.convert('RGB').resize((f['w'],f['h']),Image.LANCZOS).save(out,quality=94); return sc
if __name__=='__main__':
    for fn,f in EXTRA.items(): print(fn,'scale %.2f'%build(fn,f))
