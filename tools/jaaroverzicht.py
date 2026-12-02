"""Festive year-in-review video for Online Sales Specialist (nacht style).

python3 jaaroverzicht.py <out.mp4> [<still.png>]

Five scenes over 20 seconds: Dit was 2026, Nieuwe naam (real logo file),
Nieuwe websites (real client screenshots), Reviews (4,9 op Google), Op naar 2027.
Brass and chalk confetti throughout. No music: Steven adds it himself.
Only facts that are on onlinesalesspecialist.nl; no invented numbers.
"""
import json, pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
from build import CSS

HERE = pathlib.Path(__file__).resolve().parent
out = sys.argv[1]
still = sys.argv[2] if len(sys.argv) > 2 else None

STAR = '<svg width="58" height="58" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="none" stroke="#C9A45C" stroke-width="1.6" stroke-linejoin="round"/></svg>'
BIGSTAR = '<svg width="86" height="86" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.2l7.1-.6z" fill="#C9A45C"/></svg>'
CLIENTS = [("drents-barbershop", "Drents Barbershop"), ("rfrm", "RFRM Pilates"), ("daro", "DARO Interior"),
           ("clinic-noord", "Clinic Noord"), ("my-paradiso", "My Paradiso"), ("patberg", "Patberg Meubelstoffering")]


def head(lines, size, lh, top):
    h = ""
    for i, (t, lint) in enumerate(lines):
        if lint:
            h += (f'<div class="ln" style="height:{lh}px;position:relative"><div class="bar" style="position:absolute;left:-88px;top:0;height:100%;width:0;background:#C9A45C"></div>'
                  f'<div class="in" style="position:relative;display:inline-block;padding-right:18px;color:#121110">{t}</div></div>')
        else:
            h += f'<div class="ln" style="height:{lh}px"><div class="in">{t}</div></div>'
    return f'<div class="head" style="top:{top}px;font-size:{size}px;line-height:{lh}px">{h}</div>'


def label(t):
    return f'<div class="label">{t}</div>'


tiles = "".join(
    f'<div class="pop" style="position:absolute;left:{88 + (i % 2) * 460}px;top:{540 + (i // 2) * 200}px;width:444px">'
    f'<div style="border:3px solid #3A3834;border-radius:14px;overflow:hidden;height:150px"><img src="assets/{c}.jpg" style="width:100%;height:100%;object-fit:cover;object-position:top"></div>'
    f'<div style="margin-top:8px;color:#EDEAE3;font-weight:600;font-size:20px;letter-spacing:1px">{n}</div></div>'
    for i, (c, n) in enumerate(CLIENTS))

PH = json.load(open(HERE / "assets" / "phones.json"))
PHONES = "".join(
    f'<div class="ph" data-n="{n}" style="position:absolute;left:384px;top:10px;width:312px;height:650px;border-radius:48px;background:#2A2724;padding:11px;box-shadow:0 0 0 2px #3A3834, 0 30px 60px rgba(0,0,0,0.55)">'
    f'<div style="position:relative;width:290px;height:628px;border-radius:38px;overflow:hidden;background:#EDEAE3">'
    f'<img src="assets/m/{c}.jpg" style="width:100%;display:block">'
    f'<div style="position:absolute;left:107px;top:10px;width:76px;height:18px;border-radius:9px;background:#121110"></div></div></div>'
    for c, n in PH)
REVIEWS = [
    ("Binnen een uur aangepakt en opgelost", "Bé van Veen"), ("Hele mooie website", "Andries Nijdam"),
    ("Top bedrijf super service zeer goed", "Peter Schreuder"), ("Een fantastische ervaring", "Trap Cosmetics"),
    ("Goed geluisterd naar mijn wensen", "Metaalhandel Groningen"), ("Snel en vakkundig opgelost", "Erwin Bakker"),
    ("Steven denkt goed mee", "Michael Rouwkema"), ("Heel blij met het resultaat", "Willem O."),
    ("Super mooie professionele website", "Esther Deekens"), ("Echt een vakman in zijn werk", "Rosaline McDonald"),
    ("Fijne samenwerking en snelle reactie", "Hugo Blokzijl"), ("Hij luistert goed", "DARO Interior"),
    ("Heel erg blij met het resultaat", "Robin Kruijer"), ("Altijd bereikbaar", "M W"),
    ("Denkt in mogelijkheden", "Fight sportswear"), ("Zeer goede communicatie", "Schildersbedrijf Het Hoge Noorden"),
    ("Makkelijk en overzichtelijk gebouwd", "Remon Meerer"), ("Fijne samenwerking, zeker aan te raden", "Mirthe van de Ven"),
    ("Zeer tevreden over het resultaat en de samenwerking", "Alwin Prenger"), ("Korte lijnen", "Richard Berghuis"),
]

scenes = [
    # 1 Dit was 2026
    label("Jaaroverzicht") + head([("Dit was", False), ("2026.", True)], 230, 236, 330)
    + '<div class="pop" style="position:absolute;left:88px;top:860px;width:880px;color:#EDEAE3;font-weight:500;font-size:36px;line-height:1.35">Een jaar om nooit te vergeten. Dit hebben we samen met jullie neergezet.</div>',
    # 2 Nieuwe naam: old logo, brass wipe, new logo (old logo only if the file is there)
    label("Rebranding") + head([("Nieuwe", False), ("naam.", True)], 150, 160, 230)
    + ('<div class="pop" style="position:absolute;left:100px;top:580px;width:880px;height:440px">'
       '<div id="oldlogo" style="position:absolute;left:0;top:110px;width:880px;height:220px;border-radius:26px;background:#FFFFFF;display:flex;align-items:center;justify-content:center"><img src="assets/old-logo.png" style="width:780px"></div>'
       '<img id="newlogo" src="assets/oss-logo-op-donker.png" style="position:absolute;left:220px;top:0;width:440px;height:440px;object-fit:contain;clip-path:inset(0 100% 0 0)">'
       '<div id="wipe" style="position:absolute;top:-20px;bottom:-20px;left:0;width:26px;background:#C9A45C;opacity:0"></div></div>'
       '<div id="lgtag" class="pop" style="position:absolute;left:0;width:1080px;top:1040px;text-align:center;color:#9A958C;font-weight:600;font-size:20px;letter-spacing:5px;text-transform:uppercase">Voorheen</div>'
       if (HERE / "assets" / "old-logo.png").exists() else
       '<img class="pop" src="assets/oss-logo-op-donker.png" style="position:absolute;left:330px;top:590px;width:420px">')
    + '<div class="pop" style="position:absolute;left:88px;top:1090px;width:904px;text-align:center;color:#EDEAE3;font-weight:500;font-size:34px">Nieuwe huisstijl. Nieuwe website.</div>',
    # 3 Nieuwe websites: a belt of phones moving left to right
    label("Websites en webshops") + head([("Websites die", False), ("we bouwden.", True)], 110, 118, 220)
    + '<div class="pop" id="stage" style="position:absolute;left:0;top:466px;width:1080px;height:680px;perspective:1400px">' + PHONES + '</div>'
    + '<div id="pname" class="pop" style="position:absolute;left:0;width:1080px;top:1138px;text-align:center;color:#EDEAE3;font-weight:600;font-size:23px;letter-spacing:1px"></div>',
    # 4 Reviews: they pop up like fireworks
    label("Reviews") + head([("4,9 op", False), ("Google.", True)], 150, 158, 220)
    + '<div id="revs" style="position:absolute;inset:0"></div>',
    # 5 Op naar 2027
    label("Bedankt") + head([("Op naar", False), ("2027.", True)], 230, 236, 330)
    + '<div class="pop" style="position:absolute;left:88px;top:860px;width:880px;color:#EDEAE3;font-weight:500;font-size:36px;line-height:1.35">Bedankt aan al onze klanten, partners en volgers. Fijne jaarwisseling.</div>',
]
# scene windows (start, end); the last one holds to the end
WIN = [(0.0, 3.6), (3.6, 7.6), (7.6, 21.6), (21.6, 30.8), (30.8, 99)]
DUR = 35.5

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
.scene{{position:absolute;inset:0;opacity:0}}
.scene .in,.scene .pop{{opacity:0}}
.c{{position:absolute;border-radius:2px}}
</style></head><body><div id="root">
<div id="fx" style="position:absolute;inset:0;pointer-events:none;z-index:5"></div>
{''.join(f'<div class="scene" id="s{i}">{s}</div>' for i, s in enumerate(scenes))}
<div style="position:absolute;left:868px;top:72px;width:124px;height:124px;border-radius:22px;border:3px solid #C9A45C;background:#1C1A18;box-shadow:0 10px 0 #2A2724;display:flex;align-items:center;justify-content:center">{STAR}</div>
<img class="footer" src="footer.png"><div class="corner">Jaaroverzicht 2026</div>
</div>
<script>
const WIN = {json.dumps([list(w) for w in WIN])};
const out = t => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
const ease = t => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, t)));
function rnd(i, k) {{ const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }}
const fx = document.getElementById('fx'); const conf = [];
const COLS = ['#C9A45C', '#C9A45C', '#EDEAE3', '#A88435'];
for (let i = 0; i < 90; i++) {{
  const d = document.createElement('div'); d.className = 'c';
  d.style.width = (8 + rnd(i, 1) * 10) + 'px'; d.style.height = (4 + rnd(i, 2) * 6) + 'px';
  d.style.background = COLS[Math.floor(rnd(i, 3) * 4)]; fx.appendChild(d);
  conf.push({{d, x: rnd(i, 4) * 1080, a: (rnd(i, 5) - 0.5) * 2.4, v: 700 + rnd(i, 6) * 700, sp: 120 + rnd(i, 7) * 160, ph: rnd(i, 8) * 6.28, r: rnd(i, 9) * 720}});
}}

const FIRE = [[31.2,300,520],[31.9,790,430],[32.6,540,300],[33.3,860,680],[34.0,230,720],[34.6,640,560]];
const FW = FIRE.map(([t0, x, y], f) => {{
  const sp = [];
  for (let k = 0; k < 44; k++) {{ const s = document.createElement('div'); s.className = 'c'; s.style.width = s.style.height = "10px"; s.style.borderRadius = "50%"; s.style.background = (k + f) % 3 ? '#C9A45C' : '#EDEAE3'; s.style.opacity = 0; s.style.boxShadow = '0 0 10px rgba(201,164,92,0.8)'; fx.appendChild(s); sp.push({{s, a: k / 44 * 6.283, v: 230 + rnd(f, k) * 90}}); }}
  return {{t0, x, y, sp}};
}});
function fireworks(t) {{
  FW.forEach(w => {{ const b = (t - w.t0) / 1.3;
    w.sp.forEach(p => {{ if (b < 0 || b > 1) {{ p.s.style.opacity = 0; return; }}
      const r = out(b) * p.v; p.s.style.left = (w.x + Math.cos(p.a) * r) + 'px'; p.s.style.top = (w.y + Math.sin(p.a) * r + 140 * b * b) + 'px';
      p.s.style.opacity = (1 - b) * (0.7 + 0.3 * Math.sin(t * 40 + p.a * 5)); }}); }});
}}
function confetti(t) {{
  conf.forEach((p, i) => {{
    let x, y, o = 1;
    const b = t - 0.4;                      // opening burst from the centre
    const rain = t - 31.0;                  // rain in the closing scene
    if (rain > 0) {{
      y = ((rnd(i, 10) * 1500) + rain * p.sp) % 1450 - 60; x = p.x + Math.sin(rain * 2 + p.ph) * 30; o = 0.85;
    }} else if (b > 0 && b < 2.6) {{
      const cx = 540, cy = 560; const vx = Math.sin(p.a) * p.v, vy = -Math.cos(p.a) * p.v;
      x = cx + vx * b * 0.8; y = cy + vy * b * 0.8 + 520 * b * b; o = Math.max(0, 1 - b / 2.6);
    }} else {{ p.d.style.opacity = 0; return; }}
    p.d.style.opacity = o; p.d.style.left = x + 'px'; p.d.style.top = y + 'px';
    p.d.style.transform = `rotate(${{p.r + t * 360 * (i % 2 ? 1 : -1)}}deg)`;
  }});
}}

const REV = {json.dumps(REVIEWS)};
const revs = document.getElementById('revs');
const SLOTS = [[88,590],[560,610],[130,745],[580,765],[88,900],[540,920],[170,1040],[590,1050]];
const R = REV.map(([q, a], i) => {{
  const d = document.createElement('div');
  d.style.cssText = 'position:absolute;width:430px;padding:18px 22px;border-radius:18px;background:#1C1A18;border:2px solid #3A3834;opacity:0;transform-origin:center';
  d.innerHTML = '<div style="color:#C9A45C;font-size:22px;letter-spacing:3px">\u2605\u2605\u2605\u2605\u2605</div>'
    + '<div style="margin-top:6px;color:#EDEAE3;font-weight:600;font-size:27px;line-height:1.25">"' + q + '"</div>'
    + '<div style="margin-top:8px;color:#9A958C;font-weight:600;font-size:15px;letter-spacing:3px;text-transform:uppercase">' + a + '</div>';
  const [x, y] = SLOTS[i % SLOTS.length]; d.style.left = x + 'px'; d.style.top = y + 'px'; revs.appendChild(d);
  const sp = [];
  for (let k = 0; k < 14; k++) {{ const s = document.createElement('div'); s.className = 'c'; s.style.width = s.style.height = '7px'; s.style.borderRadius = '50%'; s.style.background = k % 3 ? '#C9A45C' : '#EDEAE3'; s.style.opacity = 0; revs.appendChild(s); sp.push({{s, a: k / 14 * 6.283 + rnd(i, k) * 0.3, v: 120 + rnd(k, i) * 90}}); }}
  return {{d, sp, x: x + 215, y: y + 70, t0: 0.9 + i * 0.36}};
}});
function reviews(lt) {{
  R.forEach(r => {{
    const u = lt - r.t0;
    const show = u < 0 ? 0 : (u < 0.25 ? out(u / 0.25) : (u < 2.4 ? 1 : 1 - out((u - 2.4) / 0.4)));
    r.d.style.opacity = show; r.d.style.transform = `scale(${{0.6 + 0.4 * Math.min(1, out(u / 0.3))}})`;
    const b = u / 0.9;
    r.sp.forEach(p => {{
      if (b < 0 || b > 1) {{ p.s.style.opacity = 0; return; }}
      const rr = out(b) * p.v; p.s.style.left = (r.x + Math.cos(p.a) * rr * 1.6) + 'px'; p.s.style.top = (r.y + Math.sin(p.a) * rr + 60 * b * b) + 'px'; p.s.style.opacity = 1 - b;
    }});
  }});
}}

function frame(t) {{
  WIN.forEach(([a, e], i) => {{
    const s = document.getElementById('s' + i);
    const vis = t >= a - 0.01 && t < e;
    const fadeOut = i < WIN.length - 1 ? 1 - out((t - (e - 0.4)) / 0.4) : 1;
    s.style.opacity = vis ? fadeOut : 0;
    if (!vis) return;
    const lt = t - a;
    s.querySelectorAll('.in').forEach((el, j) => {{
      const k = out((lt - 0.1 - j * 0.25) / 0.5);
      el.style.opacity = k; el.style.transform = `translateY(${{(1 - k) * 40}}px)`;
    }});
    s.querySelectorAll('.bar').forEach(bar => {{
      const w = bar.nextElementSibling.getBoundingClientRect().width + 88;
      bar.style.width = (ease((lt - 0.55) / 0.55) * w) + 'px';
    }});
    s.querySelectorAll('.pop').forEach((el, j) => {{
      const k = out((lt - 0.9 - j * 0.14) / 0.5);
      el.style.opacity = k; el.style.transform = `translateY(${{(1 - k) * 24}}px) scale(${{0.96 + 0.04 * k}})`;
    }});
  }});
  const nl = document.getElementById('newlogo');
  if (nl) {{ const lt = t - 3.6, k = ease((lt - 1.9) / 0.7);
    const vis = Math.max(0, Math.min(1, (k * 880 - 220) / 440)); nl.style.clipPath = `inset(0 ${{(1 - vis) * 100}}% 0 0)`;
    document.getElementById('oldlogo').style.clipPath = `inset(0 0 0 ${{k * 100}}%)`;
    const wp = document.getElementById('wipe'); wp.style.left = (k * 880 - 13) + 'px'; wp.style.opacity = (k > 0 && k < 1) ? 1 : 0;
    document.getElementById('lgtag').textContent = k > 0.5 ? 'Nu: Online Sales Specialist' : 'Voorheen'; }}
  const phs = [...document.querySelectorAll('.ph')];
  if (phs.length) {{
    const lt = t - 7.6, N = phs.length;
    const u = Math.max(0, Math.min(1, (lt - 0.6) / 12.9));
    const A = 0.12, s = u < A ? u * u / (2 * A * (1 - A)) : (u < 1 - A ? (u - A / 2) / (1 - A) : 1 - (1 - u) * (1 - u) / (2 * A * (1 - A)));
    const c = (N - 1) * s;
    let best = 0, bd = 99;
    phs.forEach((el, i) => {{
      const d = i - c, ad = Math.abs(d);
      const sc = Math.max(0.5, 1 - 0.2 * ad), x = d * 300;
      el.style.transform = `translateX(${{x}}px) scale(${{sc}}) rotateY(${{Math.max(-45, Math.min(45, -d * 22))}}deg)`;
      el.style.zIndex = String(1000 - Math.round(ad * 100));
      el.style.opacity = ad > 3.2 ? 0 : (ad > 2.2 ? 1 - (ad - 2.2) : 1);
      el.style.filter = `brightness(${{1 - Math.min(0.5, ad * 0.22)}})`;
      if (ad < bd) {{ bd = ad; best = i; }}
    }});
    const pn = document.getElementById('pname'); pn.textContent = phs[best].dataset.n;
  }}
  reviews(t - 21.6);
  confetti(t);
  fireworks(t);
}}
</script></body></html>"""

page = HERE / "anim-jaar.html"
page.write_text(html)
frames = HERE / "frames-jaar"
shutil.rmtree(frames, ignore_errors=True)
frames.mkdir()
FPS = 30
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto("file://" + str(page))
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(400)
    for n in range(int(FPS * DUR)):
        pg.evaluate("t => frame(t)", n / FPS)
        pg.screenshot(path=str(frames / f"f{n:04d}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
    if still:  # still for Google and Pinterest: closing scene without confetti
        pg.evaluate("t => { frame(t); document.getElementById('fx').style.display = 'none'; }", 35.0)
        pg.screenshot(path=still, clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
    b.close()
from sfx import make_audio_music as make_audio
ev = [(0.35, "bang"), (3.5, "whoosh"), (5.45, "whoosh"), (7.5, "whoosh"), (21.5, "whoosh"), (30.7, "whoosh")]
ev += [(7.6 + 0.7 + k * 0.42, "tick") for k in range(len(PH))]
ev += [(21.6 + 0.9 + i * 0.36, "pop") for i in range(len(REVIEWS))]
ev += [(t0 - 0.05, "bang") for t0 in (31.2, 31.9, 32.6, 33.3, 34.0, 34.6)]
wav = str(HERE / "audio.wav")
make_audio(DUR, ev, wav)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%04d.png"), "-i", wav,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
shutil.rmtree(frames, ignore_errors=True)
page.unlink()
print("ok", out)
