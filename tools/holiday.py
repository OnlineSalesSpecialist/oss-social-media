import sys
from build import CSS, head_html, shoot, page
from PIL import Image
STAR='<svg width="58" height="58" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="none" stroke="#C9A45C" stroke-width="1.6" stroke-linejoin="round"/></svg>'
TILE=f'<div style="position:absolute;left:868px;top:72px;width:124px;height:124px;border-radius:22px;border:3px solid #C9A45C;background:#1C1A18;box-shadow:0 10px 0 #2A2724;display:flex;align-items:center;justify-content:center">{STAR}</div>'
def make(label, lines, size, lh, top, sub, corner, out):
    body=(f'<div class="label">{label}</div>{TILE}'+head_html(lines,size,lh,top)+
      f'<div style="position:absolute;left:88px;top:{top+lh*len(lines)+40}px;width:880px;color:#EDEAE3;font-weight:500;font-size:34px;line-height:1.35">{sub}</div>'
      f'<img class="footer" src="footer.png"><div class="corner">{corner}</div>')
    print(shoot(page(body), out+'.png'))
    Image.open(out+'.png').convert('RGB').save(out+'-tiktok.jpg',quality=95,subsampling=0)
if sys.argv[1]=='kerst':
    make('Fijne feestdagen',[('Bedankt',False),('voor het',False),('vertrouwen.',True)],160,172,340,'Fijne kerstdagen, met tijd voor de mensen om je heen.','Kerst 2026','/home/claude/social/52-kerst')
else:
    make('Oud en nieuw',[('Op een',False),('sterk',False),('2027.',True)],180,192,330,'Bedankt voor een mooi jaar. Een gezond en succesvol nieuwjaar.','Gelukkig nieuwjaar','/home/claude/social/53-nieuwjaar')
