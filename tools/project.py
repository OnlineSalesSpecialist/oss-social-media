import sys, subprocess, shutil, pathlib
from build import CSS, head_html, HERE
from playwright.sync_api import sync_playwright
cid, name, domain, out = sys.argv[1:5]
review = sys.argv[5] if len(sys.argv) > 5 else ""
reviewer = sys.argv[6] if len(sys.argv) > 6 else ""
vh = 500 if review else 561
TILE = '<div style="position:absolute;left:868px;top:72px;width:124px;height:124px;border-radius:22px;border:3px solid #C9A45C;background:#1C1A18;box-shadow:0 10px 0 #2A2724;display:flex;align-items:center;justify-content:center"><svg width="56" height="46" viewBox="0 0 56 46"><path d="M6 24 L21 39 L50 8" fill="none" stroke="#C9A45C" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
lines=[("Nieuwe website voor",False),(name+".",True)]
size = 96
STAR='<svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="#C9A45C"/></svg>'
REV = (f'<div style="position:absolute;left:88px;top:1024px;width:904px"><div style="display:flex;gap:6px">{STAR*5}</div>'
       f'<div style="margin-top:12px;color:#EDEAE3;font-weight:500;font-size:27px;line-height:1.3">"{review}"</div>'
       f'<div style="margin-top:8px;color:#9A958C;font-weight:600;font-size:18px;letter-spacing:4px;text-transform:uppercase">{reviewer}</div></div>') if review else ''
body = (f'<div class="label">Nieuw project</div>{TILE}' + head_html(lines,size,108,214) +
 f'''<div style="position:absolute;left:88px;top:{436 if review else 470}px;width:904px;border:3px solid #3A3834;border-radius:22px;overflow:hidden;background:#1C1A18">
 <div style="height:58px;display:flex;align-items:center;gap:12px;padding:0 22px;background:#2A2724">
  <i style="width:13px;height:13px;border-radius:50%;background:#C9A45C"></i><i style="width:13px;height:13px;border-radius:50%;background:#5A564F"></i><i style="width:13px;height:13px;border-radius:50%;background:#5A564F"></i>
  <div style="margin-left:18px;height:36px;padding:0 22px;border-radius:18px;background:#121110;color:#EDEAE3;font-weight:600;font-size:21px;display:flex;align-items:center;letter-spacing:.5px">{domain}</div></div>
 <video id="v" src="{cid}.mp4" poster="{cid}-poster.jpg" muted style="display:block;width:898px;height:{vh}px;object-fit:cover;object-position:top"></video></div>
 {REV}<img class="footer" src="footer.png"><div class="corner">Opgeleverd</div>''')
html=f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div id='root'>{body}</div></body></html>"
f=HERE/'proj.html'; f.write_text(html)
fr=HERE/'pframes'; shutil.rmtree(fr,ignore_errors=True); fr.mkdir()
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{cid}.mp4']).decode())
FPS=30; dur=min(dur,24.0)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/google/chrome/chrome',args=['--allow-file-access-from-files','--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':1080,'height':1350}); pg.goto('file://'+str(f))
    pg.evaluate('document.fonts.ready'); pg.wait_for_function('document.getElementById("v").readyState>=2')
    print('headline right', pg.evaluate("document.querySelector('.lint').getBoundingClientRect().right"))
    n=int(dur*FPS)
    for i in range(n):
        pg.evaluate('t=>new Promise(r=>{const v=document.getElementById("v");v.onseeked=()=>requestAnimationFrame(()=>r());v.currentTime=t;})', i/FPS)
        pg.screenshot(path=str(fr/f'f{i:04d}.png'))
    pg.evaluate('new Promise(r=>{const v=document.getElementById("v");v.onseeked=()=>r();v.currentTime=0})')
    pg.screenshot(path=out+'.png')
    b.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',str(fr/'f%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',out+'.mp4'],check=True)
