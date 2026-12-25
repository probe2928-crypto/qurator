#!/usr/bin/env python3
"""앱 실제 화면 캡처 (연출아 2026-12-25).
로컬 QURATOR 사이트(저장소 루트)를 열어 「진주 귀걸이를 한 소녀」 작품 화면 → 몰입 모드를 찍는다.
- 위키미디어 그림 요청은 ad-assets 브랜치의 같은 그림(w-pearl.jpg)으로 돌려준다(이 환경은 위키미디어 차단).
- Google Fonts 요청은 같은 서체의 @fontsource 로컬 woff2 CSS로 바꿔치기한다.
- 앱스토어 띠 등 외부 로고 요소는 숨긴다(애플 로고 0).
usage: python3 src/capture.py   (저장소 루트에서 http.server 8765 를 먼저 띄운다)
"""
import asyncio, pathlib, re, glob, json
from playwright.async_api import async_playwright

FS = pathlib.Path('/tmp/claude-0/fs')
ART = pathlib.Path('/tmp/claude-0/aa/img/w-pearl.jpg')
import sys
WID = sys.argv[1] if len(sys.argv) > 1 else 'w-pearl'
ART = pathlib.Path(f'/tmp/claude-0/aa/img/{WID}.jpg')
ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = pathlib.Path(__file__).resolve().parents[1] / 'assets/img'
OUT.mkdir(parents=True, exist_ok=True)

def font_css():
    css = []
    for pkg, weights in [('noto-serif-kr', [400, 600, 700]), ('ibm-plex-sans-kr', [400, 500, 600]),
                         ('bodoni-moda', [400, 500, 600]), ('cormorant-garamond', [400, 500, 600]), ('manrope', [600, 700])]:
        d = glob.glob(str(FS / f'fontsource-{pkg}-*/package'))[0]
        for w in weights:
            for f in [f'{d}/{w}.css', f'{d}/{w}-italic.css']:
                p = pathlib.Path(f)
                if p.exists():
                    css.append(p.read_text().replace('./files/', f'http://127.0.0.1:8765/__fs/{pkg}/'))
    s = '\n'.join(css)
    # app asks for family names as Google spells them
    return s

FONTMAP = {}
for pkg in ['noto-serif-kr', 'ibm-plex-sans-kr', 'bodoni-moda', 'cormorant-garamond', 'manrope']:
    FONTMAP[pkg] = glob.glob(str(FS / f'fontsource-{pkg}-*/package/files'))[0]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = await b.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3, locale='ko-KR')
        css = font_css()

        async def route(r):
            u = r.request.url
            if 'wikimedia.org' in u or 'wikipedia.org/w/api' in u:
                if 'api.php' in u:
                    return await r.fulfill(status=200, content_type='application/json', body='{}')
                return await r.fulfill(status=200, content_type='image/jpeg', body=ART.read_bytes())
            if 'fonts.googleapis.com' in u:
                return await r.fulfill(status=200, content_type='text/css', body=css)
            m = re.search(r'/__fs/([^/]+)/(.+)$', u)
            if m:
                return await r.fulfill(status=200, content_type='font/woff2', body=pathlib.Path(FONTMAP[m.group(1)], m.group(2)).read_bytes())
            if u.endswith('/__art.jpg'):
                return await r.fulfill(status=200, content_type='image/jpeg', body=ART.read_bytes())
            if '/data/works.json' in u:
                w = json.loads((ROOT / 'data/works.json').read_text())
                for x in w:
                    if x['id'] == WID: x['img'] = 'http://127.0.0.1:8765/__art.jpg'
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps(w, ensure_ascii=False))
            if u.split('?')[0].endswith('/assets/app.js'):
                # 화면은 그대로, 캡처에서 해설 위치(문장 17번째)로 바로 가기 위한 핸들만 노출
                js = (ROOT / 'assets/app.js').read_text().replace('const Speech = {', 'const Speech = window.__S = {', 1)
                return await r.fulfill(status=200, content_type='application/javascript', body=js)
            if u.startswith('http://127.0.0.1:8765'):
                return await r.continue_()
            return await r.abort()
        await ctx.route('**/*', route)
        pg = await ctx.new_page()
        pg.on('console', lambda m: print('console:', m.text) if m.type == 'error' else None)
        await pg.goto('http://127.0.0.1:8765/index.html#/w/'+WID, wait_until='networkidle')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.appbadge,.app-badge,.store,.ios-badge,[class*="appstore"],[class*="AppStore"],.notice,.promo,.ab,.ab-in,.ab-x{display:none!important}')
        await pg.evaluate("()=>{const a=document.querySelector('.ab-in'); if(a){let e=a; while(e.parentElement&&e.parentElement!==document.body) e=e.parentElement; e.style.display='none';}}")
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=str(OUT / 'cap-view.png'))
        # find immerse trigger
        btns = await pg.evaluate("""()=>[...document.querySelectorAll('button,a')].map(e=>({t:(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,30),c:e.className})).filter(x=>x.t)""")
        await pg.screenshot(path=str(OUT / 'cap-view.png'))
        await pg.click('button.pim'); await pg.wait_for_timeout(2500)
        await pg.screenshot(path=str(OUT / 'cap-imm0.png'))
        await pg.click('.immerse', position={'x': 180, 'y': 300}) if False else None
        await pg.click('button.play') if await pg.query_selector('.immerse button.play') else None
        await pg.wait_for_timeout(3000)
        await pg.screenshot(path=str(OUT / ('cap-imm1.png' if WID == 'w-pearl' else f'cap-imm1-{WID}.png')))
        if WID != 'w-pearl':
            info = await pg.evaluate('''()=>{const e=document.querySelector('.im-art img').getBoundingClientRect(); return [e.x,e.y,e.width,e.height]}''')
            print('IMGBOX', WID, [round(v*3,1) for v in info]); await b.close(); return
        await pg.evaluate('()=>window.__S.speakFrom(16)')
        for i in range(18):
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'/tmp/claude-0/t/tour{i:02d}.png')
        info = await pg.evaluate('''()=>{const q=s=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return {x:r.x,y:r.y,w:r.width,h:r.height,fs:cs.fontSize,lh:cs.lineHeight,ff:cs.fontFamily,c:cs.color,t:e.innerText.slice(0,80)}};
          return {art:q('.im-art'), img:q('.im-art img'), cap:q('.im-cap'), n:q('.im-n'), t:q('.im-t'), x:q('.im-x'), bar:q('.player')||q('.pbar')}}''')
        print(json.dumps(info, ensure_ascii=False, indent=1))
        await b.close()

asyncio.run(main())
