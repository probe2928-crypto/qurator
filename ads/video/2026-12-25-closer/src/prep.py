#!/usr/bin/env python3
"""재료 준비 (연출아 2026-12-25). 원본: ad-assets 브랜치(퍼블릭 도메인 3840px) + src/capture.py 실제 앱 캡처.
- 그림 3점: 원본 그대로 복사(크롭·보정 없음).
- plate-<작품>.jpg: 몰입 모드 실제 캡처(cap-imm1*.png)에서 그림·자막·카운터만 지운 바탕
  (그 자리는 index.html이 같은 원본 그림·앱 CSS 값의 글자·앱 pose 계산으로 다시 얹는다). 플레이어 바는 캡처 그대로(문장 카운터만 코드).
"""
import shutil, pathlib, numpy as np, cv2
from PIL import Image
D = pathlib.Path(__file__).resolve().parents[1] / 'assets/img'
AA = pathlib.Path('/tmp/claude-0/aa/img')
for n in ['w-pearl', 'w-greatwave', 'w-grandejatte']:
    shutil.copy(AA / f'{n}.jpg', D / f'{n}.jpg')

BOX = {'w-pearl': (103.5, 171.3, 895.2, 1060.2), 'w-greatwave': (36.7, 363.5, 1011.9, 680.1), 'w-grandejatte': (41.4, 372.6, 1000.2, 665.7)}
def plate(wid):
    src = D / ('cap-imm1.png' if wid == 'w-pearl' else f'cap-imm1-{wid}.png')
    im = cv2.imread(str(src))
    m = np.zeros(im.shape[:2], np.uint8)
    x, y, w, h = BOX[wid]; m[int(y) - 8:int(y + h) + 8, int(x) - 8:int(x + w) + 8] = 255   # art img box + margin
    m[1340:1580, 40:1040] = 255          # counter .im-n + caption .im-t
    m[1830:1885, 215:335] = 255          # bar sentence counter
    fill = im.astype(np.float32).copy()
    for yy in range(im.shape[0]):        # row-wise: masked pixels <- median of the row's unmasked background
        keep = m[yy] == 0
        if keep.any() and (~keep).any(): fill[yy, ~keep] = np.median(im[yy][keep], axis=0)
    fill = cv2.GaussianBlur(fill, (0, 0), 12)
    mm = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255.0
    out = (im * (1 - mm) + fill * mm)
    out[1686:] = np.where(m[1686:, :, None] > 0, fill[1686:], im[1686:])
    rng = np.random.default_rng(7)
    out = np.clip(out + rng.normal(0, 1.6, out.shape) * mm, 0, 255).astype(np.uint8)
    cv2.imwrite(str(D / f'plate-{wid}.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
for wid in BOX: plate(wid)
print('ok')
