
"""AWIVEST festive posters v3 - SIMPLE & CLEAN (per Dr. Agnes's feedback, 23 Dec 2026).
White backgrounds, brand colours, minimal wording. Edit SIMPLE below and run:
    python build_simple.py   -> ../exports/v3-simple/
"""
import os, sys
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import build_posters as bp
from build_posters import MAGENTA,PLUM,LIME,CHAR,WHITE,S,W
BG=os.path.join(HERE,'backgrounds')
OUT=os.path.join(HERE,'..','exports','v3-simple')
GOLD=(212,175,55); GOLDG=((246,220,140),(184,128,44))
WEB='www.awivest.com  |  info@awivest.com'; TEL='+254 748 475 347'

def E(t,c,mt=0): return dict(t='eyebrow',text=t,font='pop-sb',size=19,tr=4,color=c,mt=mt)
def T(t,f,sz,c,mt=0,lh=1.0,tr=0): return dict(t='text',text=t,font=f,size=sz,color=c,mt=mt,lh=lh,tr=tr)
def LOGO(dark=False,h=100,mt=0): return dict(t='logo',file='awi-logo-white-text.png' if dark else 'awi-logo-black-text.png',h=h,mt=mt,vcenter=True)
def FOOT(c,mt=46): return [T(WEB,'pop-m',21,c,mt=mt), T(TEL,'pop-m',21,c,mt=4)]
DIV=lambda c,mt=10: dict(t='divider',color=c,mt=mt)
WISH='May the spirit of Christmas be with you all year round.'

def xmas_script(wish=WISH):
    return [LOGO(), E("SEASON'S GREETINGS",PLUM,mt=48), T('MERRY','pop-sb',44,LIME,mt=26,tr=12),
            T('Christmas','gv',176,MAGENTA,mt=-40), DIV(PLUM,mt=-6), T(wish,'pop-m',27,CHAR,mt=18,lh=1.4)]+FOOT(PLUM)
def xmas_serif(wish):
    return [LOGO(), E("SEASON'S GREETINGS",PLUM,mt=48), T('Merry','pf-i',104,MAGENTA,mt=18),
            T('Christmas','pf-b',112,PLUM,mt=-16), DIV(LIME,mt=12), T(wish,'pop-m',27,CHAR,mt=18,lh=1.4)]+FOOT(PLUM)
def ny(wish, dark=False, eyebrow='WELCOME 2027'):
    if dark:
        return [LOGO(True), E(eyebrow,GOLD,mt=44), T('HAPPY NEW YEAR','pop-b',50,GOLD,mt=24,tr=3),
                dict(t='year',text='2027',font='pf-k',size=230,colors=[GOLDG]*4,tr=4,mt=0),
                T(wish,'pop-m',27,WHITE,mt=8,lh=1.4)]+FOOT((230,215,170))
    return [LOGO(), E(eyebrow,PLUM,mt=44), T('HAPPY NEW YEAR','pop-b',50,PLUM,mt=24,tr=3),
            dict(t='year',text='2027',font='pf-k',size=220,colors=[(MAGENTA,PLUM)]*4,tr=4,mt=0),
            T(wish,'pop-m',27,CHAR,mt=8,lh=1.4)]+FOOT(PLUM)

SIMPLE={
 '2026-12-christmas-simple-01-bells':   dict(bg='s_xmas1.png', box=(500,80,1035,1010), items=xmas_script()),
 '2026-12-christmas-simple-02-flatlay': dict(bg='s_xmas2.png', box=(50,80,560,1010), items=xmas_script('Wishing you peace, joy and love this festive season.')),
 '2026-12-christmas-simple-03-ornaments': dict(bg='s_xmas3.png', box=(130,470,950,1040), items=[x for x in xmas_serif('Wishing you and your loved ones a joyful and blessed Christmas.') if x.get('t')!='eyebrow']),
 '2026-12-christmas-simple-04-minimal': dict(bg='s_xmas4.png', box=(200,90,820,1000), items=xmas_serif(WISH)),
 '2027-01-new-year-simple-01-black-gold': dict(bg='s_ny1.png', dark=True, box=(440,80,1045,1010), items=ny("Let's toast to yesterday's achievements and tomorrow's bright future.",dark=True,eyebrow='CHEERS TO 2027')),
 '2027-01-new-year-simple-02-cheers':   dict(bg='s_ny2.png', box=(45,80,530,1010), items=ny('Here is to new opportunities, growth and shared prosperity.')),
 '2027-01-new-year-simple-03-clock':    dict(bg='s_ny3.png', box=(585,80,1050,1010), items=ny('A new year of wise investments and enduring value.',eyebrow='A NEW BEGINNING')),
 '2027-01-new-year-simple-04-sparkle':  dict(bg='s_ny4.png', box=(130,400,950,1040), items=ny('Wishing you a happy, healthy and prosperous New Year.')),
}

def build(name,cfg):
    base=bp.cover(os.path.join(BG,cfg['bg']))
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    k,y=bp.stack(base,txt,cfg['items'],cfg['box'],'center',cfg.get('dark',False))
    base.alpha_composite(txt)
    os.makedirs(OUT,exist_ok=True); rgb=base.convert('RGB')
    rgb.save(os.path.join(OUT,name+'-square-2160.png'),optimize=True)
    rgb.resize((1080,1080),Image.LANCZOS).save(os.path.join(OUT,name+'-square-1080.jpg'),quality=93)
    return k,y

if __name__=='__main__':
    for n,c in SIMPLE.items():
        k,y=build(n,c); print(f'{n}: scale {k:.2f}, ends y={y:.0f}')
