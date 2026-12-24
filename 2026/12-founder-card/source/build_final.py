"""Final approved cards (24 Dec 2026): Black & Gold, square + WhatsApp Status.
Dr. Agnes's instruction: remove everything and just say "Merry Christmas"."""
import os
from PIL import Image
import build_cards as bc
bp=bc.bp
st=bc.STY['03-black-gold']
OUT=os.path.join(bc.HERE,'..','exports','final')
def save(base,name):
    os.makedirs(OUT,exist_ok=True); w,h=base.size[0]//bc.S,base.size[1]//bc.S
    base.convert('RGB').resize((w,h),Image.LANCZOS).save(os.path.join(OUT,name+'.jpg'),quality=95)
def run():
    # square
    base,_,_=bc.square('03-black-gold',st)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    its=[bc.T('Merry\nChristmas','gv',190,bc.GOLDL,lh=0.8,v=True), bc.DIV(bc.GOLD,mt=34)]
    k,_=bp.stack(base,txt,its,(72,300,520,780),'left',True); bp.shadowed(base,txt,170,6)
    save(base,'agnes-merry-christmas-black-gold-square-1080x1080'); print('sq',k)
    # status
    base,_,_,_=bc.story('03-black-gold',st)
    txt=Image.new('RGBA',base.size,(0,0,0,0))
    its=[bc.T('Merry Christmas','gv',176,bc.GOLDL,v=True), bc.DIV(bc.GOLD,mt=30)]
    k,_=bp.stack(base,txt,its,(70,170,1010,470),'center',True); bp.shadowed(base,txt,170,6)
    save(base,'agnes-merry-christmas-black-gold-whatsapp-status-1080x1920'); print('st',k)
if __name__=='__main__': run()
