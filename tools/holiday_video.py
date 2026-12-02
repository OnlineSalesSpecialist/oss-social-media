"""Animated holiday posts (Christmas, New Year) in the OSS nacht style.

python3 holiday_video.py kerst <out.mp4>
python3 holiday_video.py nieuwjaar <out.mp4>

Lines rise in one by one, the brass ribbon sweeps in behind the key word,
then the subtitle appears. Christmas: slow falling brass flakes.
New Year: 2026 rolls over to 2027, with a small burst of brass sparks.
The last frame matches the still post. No music: Steven adds it himself.
"""
import math, pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
from build import CSS

HERE = pathlib.Path(__file__).resolve().parent
kind, out = sys.argv[1], sys.argv[2]

STAR = '<svg width="58" height="58" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="none" stroke="#C9A45C" stroke-width="1.6" stroke-linejoin="round"/></svg>'

if kind == "kerst":
    label, corner = "Fijne feestdagen", "Kerst 2026"
    lines = ["Bedankt", "voor het"]
    lint_old, lint_new = None, "vertrouwen."
    size, lh, top = 160, 172, 340
    sub = "Fijne kerstdagen, met tijd voor de mensen om je heen."
else:
    label, corner = "Oud en nieuw", "Gelukkig nieuwjaar"
    lines = ["Op een", "sterk"]
    lint_old, lint_new = "2026.", "2027."
    size, lh, top = 180, 192, 330
    sub = "Bedankt voor een mooi jaar. Een gezond en succesvol nieuwjaar."

plain = "".join(f'<div class="ln" style="height:{lh}px;overflow:hidden"><div class="in">{t}</div></div>' for t in lines)
first = lint_old or lint_new
lint = (f'<div class="ln" style="height:{lh}px;overflow:hidden;position:relative">'
        f'<div id="bar" style="position:absolute;left:-88px;top:0;height:100%;background:#C9A45C;width:0"></div>'
        f'<div class="in" style="position:relative;color:#121110;display:inline-block;padding-right:18px">'
        f'<span id="w1" style="display:inline-block">{first}</span></div>'
        + (f'<div id="w2" style="position:absolute;left:0;top:{lh}px;color:#121110">{lint_new}</div>' if lint_old else "")
        + '</div>')

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
.head .in{{transform:translateY(40px);opacity:0}}
.flake{{position:absolute;border-radius:50%;background:#C9A45C}}
</style></head><body><div id="root">
<div id="fx" style="position:absolute;inset:0;pointer-events:none"></div>
<div class="label" id="lab" style="opacity:0">{label}</div>
<div id="tile" style="opacity:0;position:absolute;left:868px;top:72px;width:124px;height:124px;border-radius:22px;border:3px solid #C9A45C;background:#1C1A18;box-shadow:0 10px 0 #2A2724;display:flex;align-items:center;justify-content:center">{STAR}</div>
<div class="head" style="top:{top}px;font-size:{size}px;line-height:{lh}px">{plain}{lint}</div>
<div id="sub" style="opacity:0;position:absolute;left:88px;top:{top + lh * 3 + 40}px;width:880px;color:#EDEAE3;font-weight:500;font-size:34px;line-height:1.35">{sub}</div>
<img class="footer" id="foot" src="footer.png" style="opacity:0"><div class="corner" id="cor" style="opacity:0">{corner}</div>
</div>
<script>
const KIND = "{kind}";
const lines = [...document.querySelectorAll('.head .in')];
const fx = document.getElementById('fx');
const flakes = [];
function rnd(i, k) {{ const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }}
if (KIND === 'kerst') {{
  for (let i = 0; i < 46; i++) {{
    const d = document.createElement('div'); d.className = 'flake';
    const s = 4 + rnd(i, 1) * 8; d.style.width = d.style.height = s + 'px';
    d.style.opacity = 0.15 + rnd(i, 2) * 0.35; fx.appendChild(d);
    flakes.push({{d, x: rnd(i, 3) * 1080, y0: rnd(i, 4) * 1350, sp: 40 + rnd(i, 5) * 70, sw: 10 + rnd(i, 6) * 24, ph: rnd(i, 7) * 6.28}});
  }}
}} else {{
  for (let i = 0; i < 28; i++) {{
    const d = document.createElement('div'); d.className = 'flake';
    const s = 6 + rnd(i, 1) * 8; d.style.width = d.style.height = s + 'px'; d.style.opacity = 0; fx.appendChild(d);
    flakes.push({{d, a: rnd(i, 2) * 6.28, v: 180 + rnd(i, 3) * 260}});
  }}
}}
const ease = t => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, t)));
const out = t => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
function frame(t) {{
  const f = out((t - 0.1) / 0.6);
  for (const id of ['lab', 'tile', 'foot', 'cor']) document.getElementById(id).style.opacity = f;
  lines.forEach((el, i) => {{
    const k = out((t - 0.5 - i * 0.35) / 0.6);
    el.style.opacity = k; el.style.transform = `translateY(${{(1 - k) * 40}}px)`;
  }});
  const bar = document.getElementById('bar');
  const w = document.querySelector('#w1').parentElement.getBoundingClientRect().width + 88;
  bar.style.width = (ease((t - 1.55) / 0.7) * w) + 'px';
  if (KIND !== 'kerst') {{
    const k = ease((t - 3.4) / 0.6);
    document.getElementById('w1').style.transform = `translateY(${{-k * {lh}}}px)`;
    document.getElementById('w2').style.transform = `translateY(${{-k * {lh}}}px)`;
    const b = (t - 3.9) / 1.4;
    flakes.forEach(p => {{
      if (b < 0 || b > 1) {{ p.d.style.opacity = 0; return; }}
      const r = out(b) * p.v, cx = 88 + w * 0.55, cy = {top} + {lh} * 2.5;
      p.d.style.left = (cx + Math.cos(p.a) * r) + 'px'; p.d.style.top = (cy + Math.sin(p.a) * r) + 'px';
      p.d.style.opacity = 0.9 * (1 - b);
    }});
  }} else {{
    flakes.forEach(p => {{
      const y = (p.y0 + t * p.sp) % 1400 - 30;
      p.d.style.left = (p.x + Math.sin(t * 0.9 + p.ph) * p.sw) + 'px'; p.d.style.top = y + 'px';
    }});
  }}
  document.getElementById('sub').style.opacity = out((t - (KIND === 'kerst' ? 2.4 : 4.4)) / 0.8);
}}
</script></body></html>"""

page = HERE / f"anim-{kind}.html"
page.write_text(html)
frames = HERE / f"frames-{kind}"
shutil.rmtree(frames, ignore_errors=True)
frames.mkdir()
FPS, DUR = 30, 9.0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto("file://" + str(page))
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(300)
    for n in range(int(FPS * DUR)):
        pg.evaluate("t => frame(t)", n / FPS)
        pg.screenshot(path=str(frames / f"f{n:04d}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
    b.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], check=True)
shutil.rmtree(frames, ignore_errors=True)
page.unlink()
print("ok", out)
