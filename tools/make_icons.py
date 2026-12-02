"""Make the Tip (lamp) and Mythe of feit (scale) tiles from the Herkenbaar tile."""
from playwright.sync_api import sync_playwright
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
G = "#C9A45C"
LAMP = f'''<svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="{G}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">
<path d="M17 31 C17 27 11 24 11 17 A13 13 0 0 1 37 17 C37 24 31 27 31 31 Z"/><path d="M18 37 H30"/><path d="M20 43 H28"/><path d="M24 31 V22 M20 20 L24 23 L28 20"/></svg>'''
SCALE = f'''<svg width="50" height="48" viewBox="0 0 50 48" fill="none" stroke="{G}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">
<path d="M25 6 V42"/><path d="M15 42 H35"/><path d="M8 12 H42"/><circle cx="25" cy="6" r="1.5" fill="{G}"/>
<path d="M8 12 L2 27 M8 12 L14 27"/><path d="M1 27 A7 7 0 0 0 15 27 Z"/>
<path d="M42 12 L36 27 M42 12 L48 27"/><path d="M35 27 A7 7 0 0 0 49 27 Z"/></svg>'''
for name, svg in (("icon-tip.png", LAMP), ("icon-mythe.png", SCALE)):
    html = f'''<html><body style="margin:0;background:#121110"><div style="position:relative;width:148px;height:156px;background:url(icon-herk.png)">
<div style="position:absolute;left:38px;top:38px;width:72px;height:72px;background:#1C1A18"></div>
<div style="position:absolute;left:0;top:0;width:148px;height:148px;display:flex;align-items:center;justify-content:center">{svg}</div></div></body></html>'''
    f = HERE / "icon.html"; f.write_text(html)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/google/chrome/chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 148, "height": 156}, device_scale_factor=1)
        pg.goto("file://" + str(f)); pg.wait_for_timeout(200)
        pg.screenshot(path=str(HERE / name), clip={"x": 0, "y": 0, "width": 148, "height": 156})
        b.close()
    f.unlink()
