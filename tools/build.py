"""Render OSS nacht-style social posts (PNG) and the choice animation (MP4).

python3 build.py herk  -> 49-herkenbaar.png + 49-herkenbaar.mp4
python3 build.py quote -> 49-quote.png + 49-quote-tiktok.jpg
"""
import json, math, pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
F = "node_modules/@fontsource/"

CSS = f"""
@font-face{{font-family:Anton;src:url({F}anton/files/anton-latin-400-normal.woff2)}}
@font-face{{font-family:'DM Sans';font-weight:600;src:url({F}dm-sans/files/dm-sans-latin-600-normal.woff2)}}
@font-face{{font-family:'DM Sans';font-weight:500;src:url({F}dm-sans/files/dm-sans-latin-500-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#121110}}
#root{{position:relative;width:1080px;height:1350px;background:#121110;overflow:hidden;font-family:'DM Sans'}}
.label{{position:absolute;left:88px;top:88px;height:56px;padding:0 28px;border-radius:28px;background:#2A2724;
  color:#C9A45C;font-weight:600;font-size:22px;letter-spacing:5px;display:flex;align-items:center;text-transform:uppercase}}
.icon{{position:absolute;left:856px;top:60px;width:148px;height:156px}}
.head{{position:absolute;left:88px;font-family:Anton;color:#EDEAE3;text-transform:uppercase;letter-spacing:0}}
.head div{{white-space:nowrap}}
.lint{{display:inline-block;line-height:1.08em;padding-top:.04em;background:#C9A45C;color:#121110;margin-left:-88px;padding-left:88px;padding-right:18px}}
.footer{{position:absolute;left:76px;top:1176px;width:428px;height:114px}}
.corner{{position:absolute;right:92px;top:1246px;color:#9A958C;font-weight:600;font-size:20px;letter-spacing:5px;text-transform:uppercase}}
.ask{{position:absolute;left:88px;top:854px;color:#C9A45C;font-weight:600;font-size:22px;letter-spacing:5px;text-transform:uppercase}}
.pill{{position:absolute;left:88px;width:904px;height:112px;border-radius:56px;display:flex;align-items:center;gap:26px;
  padding-left:26px;font-weight:600;font-size:38px}}
.pill .c{{width:56px;height:56px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center}}
.off{{border:3px solid #3A3834;color:#EDEAE3;background:transparent}}
.off .c{{border:3px solid #9A958C}}
.hover{{border:3px solid #5A564F;color:#EDEAE3;background:#1C1A18}}
.hover .c{{border:3px solid #9A958C}}
.sel{{border:3px solid #EDEAE3;background:#EDEAE3;color:#121110}}
.sel .c{{background:#C9A45C}}
"""
CHECK = '<svg width="30" height="30" viewBox="0 0 30 30"><path d="M6 15.5 L12.5 22 L24 9" fill="none" stroke="#121110" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def head_html(lines, size, lh, top):
    out = []
    for text, lint in lines:
        inner = f'<span class="lint">{text}</span>' if lint else text
        out.append(f"<div>{inner}</div>")
    return f'<div class="head" style="top:{top}px;font-size:{size}px;line-height:{lh}px">{"".join(out)}</div>'


def page(body):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div id='root'>{body}</div>{JS}</body></html>"


JS = """<script>
const CHECK = %s;
function setPill(i, st){
  const p = document.querySelectorAll('.pill')[i];
  p.className = 'pill ' + st;
  p.querySelector('.c').innerHTML = st === 'sel' ? CHECK : '';
}
let cur, ripple;
function init(){
  const root = document.getElementById('root');
  ripple = document.createElement('div');
  ripple.style.cssText = 'position:absolute;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:999px;border:5px solid #C9A45C;opacity:0;pointer-events:none';
  root.appendChild(ripple);
  cur = document.createElement('div');
  cur.style.cssText = 'position:absolute;left:0;top:0;width:58px;height:84px;transform-origin:4px 4px;pointer-events:none';
  cur.innerHTML = '<svg width="58" height="84" viewBox="0 0 29 42"><path d="M2 2 L2 34 L10 27 L16 40 L22 37 L16 24.5 L27 24.5 Z" fill="#EDEAE3" stroke="#121110" stroke-width="2.5" stroke-linejoin="round"></path></svg>';
  root.appendChild(cur);
  return [...document.querySelectorAll('.pill')].map(p => [p.offsetLeft, p.offsetTop, p.offsetWidth, p.offsetHeight]);
}
function frame(s){
  s.states.forEach((st, i) => setPill(i, st));
  cur.style.transform = `translate(${s.x - 4}px, ${s.y - 4}px) scale(${s.scale})`;
  ripple.style.left = s.x + 'px'; ripple.style.top = s.y + 'px';
  ripple.style.opacity = s.rOp; ripple.style.transform = `scale(${s.rScale})`;
}
</script>""" % json.dumps(CHECK)


def choice_body(label, lines, size, lh, top, ask, options, chosen, corner, icon):
    pills = ""
    for i, opt in enumerate(options):
        st = "sel" if i == chosen else "off"
        pills += f'<div class="pill {st}" style="top:{906 + i * 132}px"><div class="c">{CHECK if st == "sel" else ""}</div><span>{opt}</span></div>'
    return (f'<div class="label">{label}</div><img class="icon" src="{icon}">'
            + head_html(lines, size, lh, top)
            + f'<div class="ask">{ask}</div>{pills}<img class="footer" src="footer.png"><div class="corner">{corner}</div>')


def plain_body(label, lines, size, lh, top, corner, icon):
    return (f'<div class="label">{label}</div><img class="icon" src="{icon}">'
            + head_html(lines, size, lh, top)
            + f'<img class="footer" src="footer.png"><div class="corner">{corner}</div>')


def shoot(html, png):
    f = HERE / "page.html"
    f.write_text(html)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + str(f))
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        widths = pg.evaluate("[...document.querySelectorAll('.head div')].map(d=>d.firstChild.getBoundingClientRect?d.firstChild.getBoundingClientRect().right:0)")
        pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        b.close()
    return widths


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def animate(html, chosen, out):
    f = HERE / "anim.html"
    f.write_text(html)
    frames = HERE / "frames"
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir()
    FPS, DUR = 30, 8.0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + str(f))
        pg.evaluate("document.fonts.ready")
        rects = pg.evaluate("init()")
        pts = [(r[0] + r[2] * 0.62, r[1] + r[3] * 0.58) for r in rects]
        start = (1180.0, 1420.0)
        moves = [(0.5, 1.5, start, pts[0]), (2.1, 2.9, pts[0], pts[1]), (3.5, 4.3, pts[1], pts[chosen])]
        click = 4.55
        for n in range(int(FPS * DUR)):
            t = n / FPS
            pos = start
            for a, e, fr, to in moves:
                if t >= a:
                    k = ease((t - a) / (e - a))
                    pos = (fr[0] + (to[0] - fr[0]) * k, fr[1] + (to[1] - fr[1]) * k)
            if t > click + 0.35:
                k = ease((t - click - 0.35) / 0.9)
                pos = (pos[0] + 70 * k, pos[1] - 6 * k)
            states = ["off", "off"]
            for i, r in enumerate(rects):
                if r[0] <= pos[0] <= r[0] + r[2] and r[1] <= pos[1] <= r[1] + r[3]:
                    states[i] = "hover"
            if t >= click:
                states[chosen] = "sel"
            dt = t - click
            scale = 0.86 if 0 <= dt < 0.14 else 1.0
            rOp, rScale = (0.9 * (1 - dt / 0.6), 1 + 3.5 * (dt / 0.6)) if 0 <= dt < 0.6 else (0, 1)
            pg.evaluate("s => frame(s)", {"states": states, "x": pos[0], "y": pos[1], "scale": scale, "rOp": rOp, "rScale": rScale})
            pg.screenshot(path=str(frames / f"f{n:04d}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        b.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "herk":
        lines = [("Je wilt iets", False), ("laten zien.", False), ("Je website", False), ("kan het niet.", True)]
        body = choice_body("Herkenbaar?", lines, 122, 132, 212, "Laat het weten in de reacties",
                           ["Ja, herkenbaar", "Nee, past precies"], 0, "Wie kent het?", "icon-herk.png")
        print(shoot(page(body), "49-herkenbaar.png"))
        if len(sys.argv) > 2:
            animate(page(body.replace("pill sel", "pill off").replace(CHECK, "")), 0, "49-herkenbaar.mp4")
    else:
        lines = [("Gevonden", False), ("worden", False), ("begint met", False), ("duidelijk", True), ("zijn.", False)]
        body = plain_body("Quote van de week", lines, 142, 154, 296, "Week 49", "icon-quote.png")
        print(shoot(page(body), "49-quote.png"))
        from PIL import Image
        Image.open("49-quote.png").convert("RGB").save("49-quote-tiktok.jpg", quality=95, subsampling=0)
