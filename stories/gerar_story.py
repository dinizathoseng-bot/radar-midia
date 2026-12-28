# Gerador de STORY do Radar (1080x1920, 9:16, PNG). Uso igual ao gerar_cards.py
# Uso: python3 gerar_cards.py cards.json PASTA_SAIDA mira.png
# cards.json = lista de {"arq","org","loc","obj","val","mod","enc","extra":[...]}
import asyncio, json, pathlib, sys, shutil
from playwright.async_api import async_playwright
TPL = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;font-family:'Inter',sans-serif;background:linear-gradient(180deg,#2A1247 0%,#3d1d6b 55%,#5B2E91 100%);color:#fff;position:relative;overflow:hidden}
.arcs{position:absolute;left:-60px;bottom:-560px;width:1200px;height:1200px;border-radius:50%;border:34px solid rgba(255,255,255,.07)}
.arcs.b{left:60px;bottom:-440px;width:960px;height:960px}
.arcs.c{left:180px;bottom:-320px;width:720px;height:720px}
.top{position:absolute;left:88px;top:300px;display:flex;align-items:center;gap:20px;font-size:30px;font-weight:600}
.logo{width:64px;height:64px;border-radius:14px;background:#4a2380;display:flex;align-items:center;justify-content:center}
.pill{position:absolute;left:88px;top:420px;background:#14B8A6;color:#0f2e2b;font-weight:800;letter-spacing:6px;font-size:28px;padding:18px 28px;border-radius:40px}
.card{position:absolute;left:88px;right:88px;top:540px;background:#fff;color:#1c1330;border-radius:28px;padding:48px 48px 44px}
.org{color:#5B2E91;font-weight:700;font-size:32px}
.loc{color:#6b6480;font-size:26px;margin-top:8px}
.obj{font-size:36px;line-height:1.32;font-weight:500;margin-top:26px}
.val{font-size:68px;font-weight:800;color:#0f9488;margin-top:30px;letter-spacing:-1px}
.chips{display:flex;flex-wrap:wrap;gap:14px;margin-top:30px}
.chip{font-size:24px;padding:10px 20px;border-radius:30px;background:#ece4f7;color:#4a2380;font-weight:600}
.chip.g{background:#d5f5ef;color:#0b6b61}
.cta{position:absolute;left:88px;bottom:380px;background:#14B8A6;color:#0f2e2b;font-weight:800;font-size:31px;padding:26px 34px;border-radius:22px;max-width:520px;line-height:1.25}
.mira{position:absolute;right:30px;bottom:240px;width:430px;height:auto;object-fit:contain;filter:drop-shadow(0 18px 30px rgba(0,0,0,.35))}
</style></head><body>
<div class="arcs"></div><div class="arcs b"></div><div class="arcs c"></div>
<div class="top"><div class="logo"><svg width="40" height="40" viewBox="0 0 40 40" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"><path d="M6 30a14 14 0 0 1 28 0"/><path d="M12 30a8 8 0 0 1 16 0"/><circle cx="20" cy="30" r="2" fill="#14B8A6" stroke="#14B8A6"/></svg></div>Radar de Licitações</div>
<div class="pill">⏰ ÚLTIMOS DIAS</div>
<div class="card"><div class="org">__ORG__</div><div class="loc">__LOC__</div><div class="obj">__OBJ__</div><div class="val">__VAL__</div>
<div class="chips"><span class="chip">__MOD__</span><span class="chip g">Propostas até __ENC__</span>__EXTRA__</div></div>
<div class="cta">Receba as do seu ramo no celular · link na bio</div>
<img class="mira" src="__MIRA__">
</body></html>"""
def chrome():
    for c in ("/usr/bin/google-chrome","/usr/bin/chromium","/usr/bin/chromium-browser"):
        if pathlib.Path(c).exists(): return c
    return None
async def main(cards_path, out_dir, mira_path):
    cards=json.load(open(cards_path,encoding="utf-8"))
    out=pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    mira=pathlib.Path(mira_path).resolve().as_uri()
    async with async_playwright() as p:
        exe=chrome()
        b=await p.chromium.launch(executable_path=exe,args=["--no-sandbox"]) if exe else await p.chromium.launch(args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":1080,"height":1920})
        for c in cards:
            h=TPL.replace("__MIRA__",mira)
            for k in ("ORG","LOC","OBJ","VAL","MOD","ENC"): h=h.replace("__"+k+"__",c[k.lower()])
            h=h.replace("__EXTRA__","".join(f'<span class="chip">{e}</span>' for e in c.get("extra",[])))
            f=out/(c["arq"]+".html"); f.write_text(h,encoding="utf-8")
            await pg.goto(f.resolve().as_uri()); await pg.wait_for_timeout(400)
            await pg.screenshot(path=str(out/(c["arq"]+".png")))
            print("ok", c["arq"]+".png")
        await b.close()
if __name__=="__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3]))
