import json, sys, pathlib
from playwright.sync_api import sync_playwright

URL = "https://zzghdwn0405-byte.github.io/field-log-note/"
OUT = pathlib.Path("/workspace/browser/kmongB_live")
OUT.mkdir(parents=True, exist_ok=True)
res = {}

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        user_agent="Mozilla/5.0 (Linux; Android 14; SM-F966N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Mobile Safari/537.36")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(1500)
    res["title"] = pg.title()
    res["url"] = pg.url
    res["overflow"] = pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    res["manifest_href"] = pg.evaluate("() => document.querySelector('link[rel=manifest]')?.href || null")
    res["sw"] = pg.evaluate("""async () => {
        if (!('serviceWorker' in navigator)) return 'none';
        const r = await navigator.serviceWorker.getRegistration();
        return r ? (r.active ? 'active' : (r.installing ? 'installing' : 'waiting')) : 'unregistered';
    }""")
    res["caches"] = pg.evaluate("async () => { const ks = await caches.keys(); return ks; }")
    pg.screenshot(path=str(OUT / "live-01-onboard-390.png"))
    # first-run: pick 업종
    try:
        pg.locator("#onboard button", has_text="방문수리").first.click()
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / "live-02-main-390.png"))
    except Exception as e:
        res["onboard_click_error"] = str(e)
    # paste a message and check autofill (P1 안심번호, P3 금액 라벨 매핑)
    try:
        ta = pg.locator("textarea").first
        ta.fill("12월 8일 오후 2시 고객명: 김철수 연락처: 0507-1234-5678 주소: 목포시 석현동 공임 60,000원 부품비 25,000원")
        pg.wait_for_timeout(400)
        pg.get_by_text("자동 채우기", exact=False).first.click()
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(OUT / "live-03-autofill-390.png"), full_page=False)
        res["autofill"] = pg.evaluate("() => Array.from(document.querySelectorAll('#fields input, #fields textarea, #fields select')).map(e => (e.closest('label')?.innerText||'').trim().slice(0,12)+'='+e.value)")
    except Exception as e:
        res["autofill_error"] = str(e)
    # offline reload
    ctx.set_offline(True)
    try:
        pg.reload(wait_until="domcontentloaded")
        pg.wait_for_timeout(1200)
        res["offline_ok"] = pg.evaluate("() => document.body.innerText.length > 100")
        pg.screenshot(path=str(OUT / "live-04-offline-390.png"))
    except Exception as e:
        res["offline_error"] = str(e)
    ctx.set_offline(False)
    res["console_errors"] = errs
    b.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
