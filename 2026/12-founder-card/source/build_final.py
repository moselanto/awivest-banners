"""Final approved cards (24 Dec 2026): Black & Gold, square + WhatsApp Status.
Dr. Agnes's instruction (19:42-19:43): remove the wish line and 2027;
keep "Merry Christmas & a Happy New Year" and her name."""
import os
from PIL import Image
import build_cards as bc
bp=bc.bp
st=bc.STY['03-black-gold']
OUT=os.path.join(bc.HERE,'..','exports','final')
SUB='& A HAPPY NEW YEAR'
def save(base,name):
    os.makedirs(OUT,exist_ok=True); w,h=base.size[0]//bc.S,base.size[1]//bc.S
    base.convert('RGB').resize((w,h),Image.LANCZOS).save(os.path.join(OUT,name+'.jpg'),quality=95)
def run():
    # square: greeting + sub + divider + name, left column
    base,_,_=bc.square('03-black-gold',st)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    its=[bc.T('Merry\nChristmas','gv',176,bc.GOLDL,lh=0.8,v=True),
         bc.T(SUB,'pop-sb',30,bc.WHITE,mt=30,tr=4),
         bc.DIV(bc.GOLD,mt=30),
         bc.T(bc.NAME,'pf-i-b',50,bc.GOLDL,mt=30)]
    k,_=bp.stack(base,txt,its,(72,230,520,860),'left',True); bp.shadowed(base,txt,170,6)
    save(base,'agnes-merry-christmas-black-gold-square-1080x1080'); print('sq',k)
    # status: greeting + sub at top, name over soft fade at bottom
    base,_,name_y,_=bc.story('03-black-gold',st)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    top=[bc.T('Merry Christmas','gv',172,bc.GOLDL,v=True), bc.T(SUB,'pop-sb',36,bc.WHITE,mt=34,tr=5)]
    k,_=bp.stack(base,txt,top,(70,140,1010,500),'center',True)
    nm=[bc.T(bc.NAME,'pf-i-b',62,bc.GOLDL,v=True), dict(t='divider',color=bc.GOLD,mt=16)]
    bp.stack(base,txt,nm,(90,name_y-64,990,name_y+76),'center',True)
    bp.shadowed(base,txt,170,6)
    save(base,'agnes-merry-christmas-black-gold-whatsapp-status-1080x1920'); print('st',k)
if __name__=='__main__': run()
