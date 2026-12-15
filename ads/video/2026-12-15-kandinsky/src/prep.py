"""광고 재료 준비 (연출아 2026-12-15). 원본: ad-assets w-kandinsky7 / ui/ko-immerse-w-kandinsky7 / ui/ko-view-w-kandinsky7.
- imm-clean.jpg : 몰입 모드 캡처에서 옛 자막 띠(y 1360–1618)와 플레이어 바 카운터 '1 / 7'만 지움(인페인트·바 색 채움). 그 자리에는 컴포지션에서 현재 문장·카운터를 같은 CSS 값으로 다시 세운다.
- bar-left.png  : 플레이어 바 왼쪽 조각(일시정지 원·'해설 듣기 · …'·진행 바·'AI 도슨트 음성'), 카운터 자리는 비움.
- bar-full.png  : 플레이어 바 전체(카운터 비움) — 폰 안 위에 다시 얹어 그림 줌이 바 아래로 가게.
- k7-bg.jpg     : 훅·풀백 위아래를 채우는 같은 그림 흐린 사본(밝기 .78 — 0프레임 밝기 유지).
- view-crop.jpg : 엔드 폰용 작품 화면(헤더·그림·소장처·제목까지, y 0–1600).
"""
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageEnhance

D = 'assets/img/'
imm = cv2.imread(D + 'ui-imm1.jpg')
g = cv2.cvtColor(imm, cv2.COLOR_BGR2GRAY)
mask = np.zeros_like(g)
band = (slice(1350, 1619), slice(0, 1080))
mask[band] = (g[band] > 95).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
clean = cv2.inpaint(imm, mask, 9, cv2.INPAINT_TELEA)
# smooth the band so no ghost strokes stay (the band is a soft blur anyway)
b = clean[1350:1619].copy()
top = clean[1300:1330].astype(float).mean(0); bot = clean[1600:1618].astype(float).mean(0)
top = cv2.GaussianBlur(top[None], (0, 0), 30)[0]; bot = cv2.GaussianBlur(bot[None], (0, 0), 30)[0]
for i, y in enumerate(range(1330, 1619)):
    u = i / (1619 - 1330); clean[y] = ((1 - u) * top + u * bot).astype(np.uint8)
# player bar counter '1 / 7' → bar colour
barc = np.median(np.concatenate([clean[1770:1895, 212:220].reshape(-1, 3), clean[1900:1915, 222:448].reshape(-1, 3)]), 0)
clean[1770:1895, 222:448] = barc
clean[1655:1722, 222:462] = barc   # truncated title '해설 듣기 · …' → re-set as '해설 듣기' in DOM   # counter + 'AI 도슨트/음성' column: re-set in DOM (2-digit counter shifts the label column)
cv2.imwrite(D + 'imm-clean.jpg', clean, [cv2.IMWRITE_JPEG_QUALITY, 93])

im = Image.open(D + 'imm-clean.jpg').convert('RGB')
im.crop((0, 1620, 1080, 1920)).save(D + 'bar-full.png')


k7 = Image.open(D + 'k7.jpg').convert('RGB')
bg = k7.resize((960, 638)).filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Brightness(bg).enhance(.78)
bg.save(D + 'k7-bg.jpg', quality=88)

v = Image.open(D + 'ui-view.jpg').convert('RGB')
v.crop((0, 0, 1080, 1600)).save(D + 'view-crop.jpg', quality=92)
print('ok', barc)

# end-phone expand button (sits on the painting's lower edge; re-laid over the sharp painting)
Image.open(D + 'ui-view.jpg').convert('RGB').crop((920, 990, 1040, 1110)).save(D + 'view-btn.png')
