"""Render a set of OSS posts from a JSON spec (week round).

python3 gen.py spec.json outdir [--video]
Each item: {"kind": "tip|quote|mythe|herk", "file": "50-tip", "label": ..., "corner": ...,
            "lines": [[lint_text, rest_text], ...] (lint_text "" for a plain line),
            "options": [...], "chosen": 0|1}
"""
import json, sys, pathlib, shutil
from build import CSS, CHECK, JS, animate, HERE
from playwright.sync_api import sync_playwright
from PIL import Image

ICON = {"tip": "icon-tip.png", "quote": "icon-quote.png", "mythe": "icon-mythe.png", "herk": "icon-herk.png"}
FIT = """<script>
function fit(maxSize, top, bottom, center){
  const h = document.querySelector('.head');
  let s = maxSize;
  for (; s > 40; s -= 2) {
    h.style.fontSize = s + 'px'; h.style.lineHeight = Math.round(s * 1.085) + 'px';
    const H = h.offsetHeight;
    const t = center ? Math.round(top + (bottom - top - H) / 2) : top;
    h.style.top = t + 'px';
    const ok = [...h.children].every(d => { let r = 0; d.childNodes.forEach(n => { const g = document.createRange(); g.selectNodeContents(n); r = Math.max(r, g.getBoundingClientRect().right); }); return r <= 984; });
    if (ok && t + H <= bottom) return [s, t, H];
  }
  return [s, 0, 0];
}
</script>"""


def head(lines):
    out = []
    for lint, rest in lines:
        inner = (f'<span class="lint">{lint}</span>' if lint else "") + rest
        out.append(f"<div>{inner}</div>")
    return f'<div class="head" style="top:0">{"".join(out)}</div>'


def body(it):
    k = it["kind"]
    b = f'<div class="label">{it["label"]}</div><img class="icon" src="{ICON[k]}">' + head(it["lines"])
    if k in ("mythe", "herk"):
        b += f'<div class="ask">{it["ask"]}</div>'
        for i, opt in enumerate(it["options"]):
            st = "sel" if i == it["chosen"] else "off"
            b += f'<div class="pill {st}" style="top:{906 + i * 132}px"><div class="c">{CHECK if st == "sel" else ""}</div><span>{opt}</span></div>'
    b += f'<img class="footer" src="footer.png"><div class="corner">{it["corner"]}</div>'
    return b


def html(b):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div id='root'>{b}</div>{JS}{FIT}</body></html>"


def render(it, outdir, video):
    k = it["kind"]
    choice = k in ("mythe", "herk")
    page = html(body(it))
    f = HERE / "page.html"; f.write_text(page)
    args = (128, 212, 812, False) if choice else (150, 250, 1120, True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + str(f)); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        s, t, H = pg.evaluate(f"fit({args[0]},{args[1]},{args[2]},{str(args[3]).lower()})")
        png = outdir / (it["file"] + ".png")
        pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        fixed = pg.evaluate("document.querySelector('.head').getAttribute('style')")
        br.close()
    print(it["file"], "size", s, "top", t, "height", H)
    if k in ("tip", "quote"):
        Image.open(png).convert("RGB").save(outdir / (it["file"] + "-tiktok.jpg"), quality=95, subsampling=0)
    if choice and video:
        b = body(it).replace('<div class="head" style="top:0">', f'<div class="head" style="{fixed}">')
        b = b.replace("pill sel", "pill off").replace(CHECK, "")
        animate(html(b), it["chosen"], str(outdir / (it["file"] + ".mp4")))


if __name__ == "__main__":
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text())
    outdir = pathlib.Path(sys.argv[2]).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    only = [a for a in sys.argv[3:] if not a.startswith("--")]
    for it in spec:
        if only and it["file"] not in only:
            continue
        render(it, outdir, "--video" in sys.argv)
