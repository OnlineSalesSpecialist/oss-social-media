"""Christmas video in the OSS nacht style, with a real Christmas feel.

python3 kerst_video.py <out.mp4> <still.png>

A string of twinkling lights, falling snow, and a tree of brass lights that
builds up from the bottom with a star on top. Headline FIJNE KERST. with the
brass ribbon behind KERST. No music: Steven adds it himself.
"""
import json, math, os, pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
from build import CSS

HERE = pathlib.Path(__file__).resolve().parent
out, still = sys.argv[1], sys.argv[2]

# tree lights: rows from top (narrow) to bottom (wide)
lights = []
rows = 13
for r in range(rows):
    y = 640 + r * 36
    half = 18 + r * 13
    n = 2 + r
    for k in range(n):
        x = 820 - half + (2 * half) * (k / (n - 1) if n > 1 else 0.5)
        lights.append([round(x), y, r])
# garland along the top
garland = [[round(40 + i * 40), round(240 + 26 * math.sin(i / 26 * math.pi * 2) + 6 * (i % 2)), i] for i in range(26)]

STAR = '<svg width="58" height="58" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="none" stroke="#C9A45C" stroke-width="1.6" stroke-linejoin="round"/></svg>'
TOPSTAR = '<svg width="74" height="74" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="#C9A45C"/></svg>'

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
.in{{opacity:0}} .l{{position:absolute;border-radius:50%}} .f{{position:absolute;border-radius:50%;background:#EDEAE3}}
</style></head><body><div id="root">
<div id="fx" style="position:absolute;inset:0"></div>
<div class="label" style="top:88px">Fijne feestdagen</div>
<div style="position:absolute;left:868px;top:72px;width:124px;height:124px;border-radius:22px;border:3px solid #C9A45C;background:#1C1A18;box-shadow:0 10px 0 #2A2724;display:flex;align-items:center;justify-content:center;z-index:3">{STAR}</div>
<div class="head" style="top:300px;font-size:190px;line-height:200px">
 <div style="height:200px"><div class="in">Fijne</div></div>
 <div style="height:200px;position:relative"><div id="bar" style="position:absolute;left:-88px;top:0;height:100%;width:0;background:#C9A45C"></div><div class="in" style="position:relative;display:inline-block;padding-right:18px;color:#121110">Kerst.</div></div>
</div>
<div id="sub" style="opacity:0;position:absolute;left:88px;top:760px;width:520px;color:#EDEAE3;font-weight:500;font-size:36px;line-height:1.35">Bedankt voor het vertrouwen dit jaar. Geniet van de feestdagen, met de mensen om je heen.</div>
<div id="tree" style="position:absolute;inset:0"></div>
<div id="top" style="position:absolute;left:783px;top:575px;opacity:0;transform-origin:37px 37px">{TOPSTAR}</div>
<div style="position:absolute;left:806px;top:1110px;width:28px;height:34px;background:#2A2724;border-radius:4px"></div>
<img class="footer" src="footer.png"><div class="corner">Kerst 2026</div>
</div>
<script>
const LIGHTS = {json.dumps(lights)}, GAR = {json.dumps(garland)};
const out = t => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
const ease = t => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, t)));
function rnd(i, k) {{ const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }}
const tree = document.getElementById('tree'), fx = document.getElementById('fx');
const L = LIGHTS.map(([x, y, r], i) => {{
  const d = document.createElement('div'); d.className = 'l'; const s = 12 + rnd(i, 1) * 6;
  d.style.width = d.style.height = s + 'px'; d.style.left = (x - s / 2) + 'px'; d.style.top = (y - s / 2) + 'px';
  d.style.background = rnd(i, 2) > 0.75 ? '#EDEAE3' : '#C9A45C'; tree.appendChild(d); return {{d, r, i}};
}});
const G = GAR.map(([x, y, i]) => {{
  const d = document.createElement('div'); d.className = 'l'; d.style.width = d.style.height = '14px';
  d.style.left = (x - 7) + 'px'; d.style.top = (y - 7) + 'px'; d.style.background = i % 3 ? '#C9A45C' : '#EDEAE3';
  fx.appendChild(d); return {{d, i}};
}});
const wire = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
wire.setAttribute('width', 1080); wire.setAttribute('height', 400); wire.style.position = 'absolute'; wire.style.left = 0; wire.style.top = 0;
wire.innerHTML = '<polyline fill="none" stroke="#3A3834" stroke-width="2" points="' + GAR.map(([x, y]) => x + ',' + (y - 4)).join(' ') + '"/>';
fx.insertBefore(wire, fx.firstChild);
const F = [];
for (let i = 0; i < 70; i++) {{
  const d = document.createElement('div'); d.className = 'f'; const s = 3 + rnd(i, 3) * 7;
  d.style.width = d.style.height = s + 'px'; d.style.opacity = 0.25 + rnd(i, 4) * 0.5; fx.appendChild(d);
  F.push({{d, x: rnd(i, 5) * 1080, y0: rnd(i, 6) * 1400, sp: 50 + rnd(i, 7) * 80, sw: 12 + rnd(i, 8) * 26, ph: rnd(i, 9) * 6.28}});
}}
function frame(t) {{
  document.querySelectorAll('.in').forEach((el, j) => {{
    const k = out((t - 0.3 - j * 0.35) / 0.6); el.style.opacity = k; el.style.transform = `translateY(${{(1 - k) * 40}}px)`;
  }});
  const w = document.querySelectorAll('.in')[1].getBoundingClientRect().width + 88;
  document.getElementById('bar').style.width = (ease((t - 1.1) / 0.7) * w) + 'px';
  document.getElementById('sub').style.opacity = out((t - 2.0) / 0.8);
  L.forEach(p => {{
    const on = out((t - 1.4 - (12 - p.r) * 0.12) / 0.35);
    const tw = 0.65 + 0.35 * Math.sin(t * 3.2 + p.i * 1.7);
    p.d.style.opacity = on * tw; p.d.style.transform = `scale(${{0.4 + 0.6 * on}})`;
    p.d.style.boxShadow = `0 0 ${{8 + 10 * tw}}px rgba(201,164,92,${{0.55 * on * tw}})`;
  }});
  const st = out((t - 3.2) / 0.6);
  const top = document.getElementById('top');
  top.style.opacity = st; top.style.transform = `scale(${{0.3 + 0.7 * st + 0.05 * Math.sin(t * 2.5) * st}}) rotate(${{(1 - st) * -90}}deg)`;
  top.style.filter = `drop-shadow(0 0 ${{14 * st}}px rgba(201,164,92,0.7))`;
  G.forEach(p => {{
    const on = out((t - 0.2 - p.i * 0.04) / 0.3); const tw = 0.55 + 0.45 * Math.sin(t * 2.6 + p.i * 2.1);
    p.d.style.opacity = on * tw; p.d.style.boxShadow = `0 0 ${{10 * tw}}px rgba(201,164,92,${{0.5 * tw}})`;
  }});
  F.forEach(p => {{
    const y = (p.y0 + t * p.sp) % 1420 - 40;
    p.d.style.left = (p.x + Math.sin(t * 0.8 + p.ph) * p.sw) + 'px'; p.d.style.top = y + 'px';
  }});
}}
</script></body></html>"""

page = HERE / "anim-kerst2.html"
page.write_text(html)
frames = HERE / "frames-kerst2"
shutil.rmtree(frames, ignore_errors=True)
frames.mkdir()
FPS, DUR = 30, float(os.environ.get("KERST_DUR", "10.0"))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto("file://" + str(page))
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(300)
    for n in range(int(FPS * DUR)):
        pg.evaluate("t => frame(t)", n / FPS)
        pg.screenshot(path=str(frames / f"f{n:04d}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
    pg.evaluate("t => frame(t)", 6.0)
    pg.screenshot(path=still, clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
    b.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", out], check=True)
shutil.rmtree(frames, ignore_errors=True)
page.unlink()
print("ok", out)
