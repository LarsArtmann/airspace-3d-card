import functools
import http.server
import json
import os
import re
import subprocess
import sys
import threading

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit(
        "playwright is not installed for this Python interpreter.\n"
        "Install it with:       pip install playwright\n"
        "then fetch a browser:  python3 -m playwright install chromium"
    )

ROOT = sys.argv[1]
OUT = os.path.join(ROOT, "test", "out")
TILES = os.path.join(ROOT, "test", "tiles")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TILES, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)


class Q(H.func):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(Q, directory=ROOT)
)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_address[1]}"
tile_reqs: list[str] = []


def tile(route):
    u = route.request.url
    m = re.search(r"terrarium/(\d+)/(\d+)/(\d+)\.png", u)
    tile_reqs.append(u)
    if not m:
        return route.fulfill(status=404)
    f = os.path.join(TILES, "_".join(m.groups()) + ".png")
    if not os.path.exists(f):
        subprocess.run(["curl", "-sS", "-m", "40", "-o", f, u], check=True)
    route.fulfill(
        status=200,
        path=f,
        headers={"content-type": "image/png", "access-control-allow-origin": "*"},
    )


res = {}
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=os.environ.get("CHROME_PATH", "/usr/bin/google-chrome"),
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
        ],
    )

    def run(name, qs, steps, size=(1280, 760), fail_tiles=False):
        ctx = b.new_context(viewport={"width": size[0], "height": size[1]})
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
        pg.route(
            "**/elevation-tiles-prod/**",
            (lambda r: r.fulfill(status=503)) if fail_tiles else tile,
        )
        pg.goto(BASE + "/test/index.html?" + qs)
        ok = pg.evaluate("ready()")
        out = {"built": ok}
        for i, js in enumerate(steps):
            r = pg.evaluate(js)
            pg.evaluate("card._sc && card._sc.frame()")
            pg.screenshot(
                path=os.path.join(OUT, f"{name}-{i}.jpg"), type="jpeg", quality=80
            )
            out[f"s{i}"] = r
        out["status"] = pg.evaluate(
            "card.shadowRoot.querySelector('.status-text').textContent + ' | ' + card.shadowRoot.querySelector('.status').dataset.state"
        )
        out["sub"] = pg.evaluate("card.shadowRoot.querySelector('.sub').textContent")
        out["errors"] = errs
        res[name] = out
        ctx.close()

    F = "(()=>{card._sc.frame(); return new Promise(r=>setTimeout(()=>{card._sc.frame(); r(JSON.stringify(card._sc.info))},1200))})()"
    TK = "(()=>[...card.shadowRoot.querySelectorAll('.ticker button')].map(b=>b.textContent))()"
    run(
        "cape",
        "lat=-33.96&lon=18.41",
        [
            F,
            TK,
            "(()=>{card.shadowRoot.querySelector('.ticker button').click(); card._sc.frame(); return card.shadowRoot.querySelector('.card h2')?.textContent})()",
            "(()=>{card.shadowRoot.querySelector('[data-b=v-top]').click(); return 1})()",
            "(()=>{card.shadowRoot.querySelector('[data-b=v-house]').click(); return 1})()",
            "(()=>{card.shadowRoot.querySelector('[data-b=v-orbit]').click(); card.shadowRoot.querySelector('[data-b=s-grid]').click(); card.shadowRoot.querySelector('[data-b=x2a]').click(); return 1})()",
        ],
    )
    res["cape"]["tiles"] = len(tile_reqs)
    tile_reqs.clear()
    run("cape2", "lat=-33.96&lon=18.41", [F])
    res["cape2"]["tiles_second_load"] = len(tile_reqs)
    tile_reqs.clear()
    run("alps", "lat=47.27&lon=11.39&u=km&r=30", [F, TK])
    run("demo", "lat=47.27&lon=11.39&noent=1", [F, TK])
    run("notile", "lat=10.5&lon=20.5", [F], fail_tiles=True)
    run(
        "phone",
        "lat=-33.96&lon=18.41",
        [
            F,
            "(()=>{card.shadowRoot.querySelector('.ticker button').click(); return 1})()",
        ],
        size=(390, 760),
    )
    # cache + lifecycle in one context
    ctx = b.new_context(viewport={"width": 900, "height": 600})
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
    pg.route("**/elevation-tiles-prod/**", tile)
    pg.goto(BASE + "/test/index.html?lat=47.27&lon=11.39")
    pg.evaluate("ready()")
    pg.wait_for_timeout(500)
    n1 = len(tile_reqs)
    tile_reqs.clear()
    pg.reload()
    pg.evaluate("ready()")
    n2 = len(tile_reqs)
    life = pg.evaluate("""(async()=>{ const c=card, out={}; c.remove(); await new Promise(r=>setTimeout(r,3600)); out.disposed = !c._sc;
      document.body.appendChild(c); await ready(); out.rebuilt = !!c._sc; c._sc.frame(); await new Promise(r=>setTimeout(r,1100)); c._sc.frame(); out.ticker = c.shadowRoot.querySelectorAll('.ticker button').length;
      c.setConfig({ title:'Changed', height:'100vh', radius_km: 12, grid_m: 100, rings:[2,4], ring_unit:'nm', ticker: 3 }); await new Promise(r=>setTimeout(r,300)); await ready(); c._sc.frame(); await new Promise(r=>setTimeout(r,1100)); c._sc.frame();
      out.title = c.shadowRoot.querySelector('h1').textContent; out.info = c._sc.info; out.ticker2 = c.shadowRoot.querySelectorAll('.ticker button').length; out.canv = c.shadowRoot.querySelectorAll('canvas').length;
      out.status = c.shadowRoot.querySelector('.status-text').textContent; return out; })()""")
    pg.screenshot(path=os.path.join(OUT, "life.jpg"), type="jpeg", quality=80)
    res["cache_life"] = {
        "tiles_first": n1,
        "tiles_after_reload": n2,
        "life": life,
        "errors": errs,
    }
    loc = pg.evaluate("""(async()=>{ const out={}; const mk=()=>{const c=document.createElement('airspace-3d-card'); c.setConfig({height:'300px'}); document.body.appendChild(c); return c;};
      const st=c=>c.shadowRoot.querySelector('.status-text').textContent.slice(0,44)+'|'+c.shadowRoot.querySelector('.status').dataset.state;
      const a=mk(); a.hass={config:{latitude:0,longitude:0},states:{}}; await new Promise(r=>setTimeout(r,300)); out.zero=st(a);
      const dom=a.shadowRoot.querySelector('.wrap').firstElementChild; for(let i=0;i<20;i++) a.hass={config:{latitude:0,longitude:0},states:{}}; out.no_thrash = dom===a.shadowRoot.querySelector('.wrap').firstElementChild;
      a.hass={config:{latitude:47.27,longitude:11.39},states:{}}; for(let i=0;i<200&&!a._sc;i++) await new Promise(r=>setTimeout(r,100)); out.recovers=!!a._sc; a.remove();
      const b=mk(); b.hass={config:{},states:{}}; await new Promise(r=>setTimeout(r,300)); out.missing=st(b); b.remove();
      const c=document.createElement('airspace-3d-card'); c.setConfig({height:'300px',latitude:47.27,longitude:11.39}); document.body.appendChild(c); c.hass={config:{latitude:0,longitude:0},states:{}}; for(let i=0;i<200&&!c._sc;i++) await new Promise(r=>setTimeout(r,100)); out.card_override=!!c._sc; c.remove();
      const d=document.createElement('airspace-3d-card'); d.setConfig({height:'300px',latitude:95,longitude:11}); document.body.appendChild(d); d.hass={config:{latitude:47,longitude:11},states:{}}; await new Promise(r=>setTimeout(r,300)); out.bad=st(d); d.remove();
      return out; })()""")
    res["location"] = {"loc": loc, "errors": errs}
    # area toggle: default by width, switch, state kept, choice remembered
    AR = """(async()=>{ const R=()=>card.shadowRoot, out={}; const fr=async()=>{card._sc.frame(); await new Promise(r=>setTimeout(r,1100)); card._sc.frame();};
      await fr(); out.first=card._sc.info.n; out.shown=!R().querySelector('.grp.area').hidden; out.labels=[...R().querySelectorAll('.grp.area button')].map(b=>b.textContent+(b.getAttribute('aria-pressed')==='true'?'*':''));
      R().querySelector('[data-b=v-top]').click(); R().querySelector('[data-b=x2a]').click(); R().querySelector('[data-b=s-grid]').click(); R().querySelector('.ticker button').click(); await fr(); const sel=R().querySelector('.card h2').textContent;
      const other=R().querySelector('.grp.area button[aria-pressed=false]'); other.click(); await new Promise(r=>setTimeout(r,200)); await ready(); await fr();
      out.second=card._sc.info.n; const st=card._sc.getState(); out.kept = st.view==='top' && st.vmode==='x2a' && st.terrainStyle==='grid'; out.sel_kept = R().querySelector('.card h2')?.textContent===sel; out.saved=localStorage.getItem('airspace-3d-card.area');
      out.labels2=[...R().querySelectorAll('.grp.area button')].map(b=>b.textContent+(b.getAttribute('aria-pressed')==='true'?'*':'')); return out; })()"""
    area = {}
    for name, size in [("pc", (1280, 760)), ("phone", (390, 760))]:
        c2 = b.new_context(viewport={"width": size[0], "height": size[1]})
        p2 = c2.new_page()
        e2: list[str] = []
        p2.on(
            "console", lambda m, e2=e2: e2.append(m.text) if m.type == "error" else None
        )
        p2.on("pageerror", lambda e, e2=e2: e2.append("PAGEERR " + str(e)))
        p2.route("**/elevation-tiles-prod/**", tile)
        p2.goto(BASE + "/test/index.html?lat=-33.96&lon=18.41&wide=40")
        p2.evaluate("ready()")
        area[name] = p2.evaluate(AR)
        p2.screenshot(
            path=os.path.join(OUT, f"area-{name}.jpg"), type="jpeg", quality=80
        )
        p2.reload()
        p2.evaluate("ready()")
        area[name]["after_reload_n"] = p2.evaluate("card._sc.info.n")
        area[name]["errors"] = e2
        c2.close()
    res["area"] = {"area": area, "errors": []}
    # orbit rotation: starts on, stops on touch, Orbit button restarts it, state survives an area switch
    c3 = b.new_context(viewport={"width": 1280, "height": 760})
    p3 = c3.new_page()
    e3 = []
    p3.on("pageerror", lambda e: e3.append("PAGEERR " + str(e)))
    p3.route("**/elevation-tiles-prod/**", tile)
    p3.goto(BASE + "/test/index.html?lat=-33.96&lon=18.41&wide=40&rot=1")
    p3.evaluate("ready()")
    rot = {}
    ST = "card._sc.getState().rotating"
    SW = "(async()=>{card.shadowRoot.querySelector('.grp.area button[aria-pressed=false]').click(); await new Promise(r=>setTimeout(r,200)); await ready(); card._sc.frame();})()"
    OB = "card.shadowRoot.querySelector('[data-b=v-orbit]').click()"
    rot["start"] = p3.evaluate(ST)
    p3.evaluate(SW)
    rot["after_switch_still_on"] = p3.evaluate(ST)
    p3.mouse.move(640, 300)
    p3.mouse.down()
    p3.mouse.move(700, 310, steps=3)
    p3.mouse.up()
    rot["after_touch"] = p3.evaluate(ST)
    p3.evaluate(SW)
    rot["after_switch_still_off"] = p3.evaluate(ST)
    p3.evaluate(OB)
    rot["orbit_button_restarts"] = p3.evaluate(ST)
    p3.evaluate("card.shadowRoot.querySelector('[data-b=v-top]').click()")
    rot["top"] = p3.evaluate(ST)
    p3.evaluate(SW)
    p3.evaluate(OB)
    rot["orbit_after_top_and_switch"] = p3.evaluate(ST)
    res["rotation"] = {"rot": rot, "errors": e3}
    c3.close()
    # watched flights: highlight from the watch entity and the config list, ticker order, tags panel, add and remove
    c4 = b.new_context(viewport={"width": 1280, "height": 760})
    p4 = c4.new_page()
    e4 = []
    p4.on("console", lambda m: e4.append(m.text) if m.type == "error" else None)
    p4.on("pageerror", lambda e: e4.append("PAGEERR " + str(e)))
    p4.route("**/elevation-tiles-prod/**", tile)
    p4.goto(BASE + "/test/index.html?lat=-33.96&lon=18.41&watch=1&hl=n504x,ZZ1")
    p4.evaluate("ready()")
    W = p4.evaluate("""(async()=>{ const R=()=>card.shadowRoot, out={}; const fr=async()=>{card._sc.frame(); await new Promise(r=>setTimeout(r,1100)); card._sc.frame();};
      await fr(); const tk=()=>[...R().querySelectorAll('.ticker button')].map(b=>(b.classList.contains('hl')?'*':'')+b.textContent.slice(0,34));
      out.ticker=tk(); out.sub=R().querySelector('.sub').textContent.slice(0,46);
      out.hl_tags=[...R().querySelectorAll('.lbl.hl')].map(l=>l.textContent.slice(0,6)).sort();
      R().querySelector('[data-b=t-labels]').click(); out.pop_open=!R().querySelector('.pop').hidden; out.add_form=!R().querySelector('form.add').hidden;
      out.list=[...R().querySelectorAll('.pop .w')].map(w=>w.textContent.replace(/\\s+/g,' ').trim());
      R().querySelector('[data-b=tg-off]').click(); await fr(); out.tags_off_visible=[...R().querySelectorAll('.lbl')].filter(l=>l.style.display!=='none').map(l=>l.textContent.slice(0,6)).sort();
      const inp=R().querySelector('.pop input'); inp.value=' ba-285 '; R().querySelector('form.add').requestSubmit(); out.note=R().querySelector('.note').textContent.slice(0,12);
      R().querySelector('.pop .wx').click(); out.calls=window.calls.map(c=>c[0]+'.'+c[1]+' '+c[2].entity_id.split('.')[1]+'='+c[2].value);
      R().querySelectorAll('.pop .wsel')[1].click(); await fr(); out.far_card=[R().querySelector('.card h2')?.textContent, ...[...R().querySelectorAll('.card dd')].slice(0,2).map(d=>d.textContent), [...R().querySelectorAll('.card dt')].map(d=>d.textContent).includes('ETA')];
      R().querySelector('[data-b=pop-close]').click(); R().querySelector('.card button.x')?.click(); R().querySelector('[data-b=t-labels]').click(); R().querySelector('[data-b=tg-on]').click();
      const vis=()=>[...R().querySelectorAll('.lbl')].filter(l=>l.style.display!=='none').map(l=>l.textContent.slice(0,6)).sort();
      await fr(); out.focus_off=vis().length; R().querySelector('[data-b=fc-hl]').click(); await fr(); await fr(); out.focus_on=vis(); out.focus_ticker=tk().map(t=>t.slice(0,8)); out.focus_sub=R().querySelector('.sub').textContent.slice(0,40);
      R().querySelector('[data-b=fc-all]').click(); await fr(); out.focus_back=vis().length; R().querySelector('[data-b=tg-off]').click(); R().querySelectorAll('.pop .wsel')[1].click(); await fr();
      setHass(0, ['far1']); await fr(); out.after_remove_list=[...R().querySelectorAll('.pop .w')].length; out.after_remove_ticker=tk().slice(0,3);
      R().querySelector('[data-b=pop-close]').click(); out.pop_closed=R().querySelector('.pop').hidden; return out; })()""")
    p4.evaluate(
        "(async()=>{card.shadowRoot.querySelector('[data-b=tg-on]').click(); card.shadowRoot.querySelector('[data-b=t-labels]').click(); card._sc.frame();})()"
    )
    p4.screenshot(path=os.path.join(OUT, "watch.jpg"), type="jpeg", quality=85)
    res["watch"] = {"watch": W, "errors": e4}
    c4.close()
    b.close()
print(json.dumps(res, indent=1))
