"""글꼴 부분집합 (연출아 2026-12-25): 화면 글자만 남긴다. 명조 = Noto Serif CJK KR SemiBold(앱 Noto Serif KR과 같은 디자인), 산스 = IBM Plex Sans KR 500(앱 몰입 모드 자막 .im-t, @fontsource OFL), 라벨 = IBM Plex Mono 500."""
import glob, os, subprocess, shutil
from fontTools.ttLib import TTCollection, TTFont
SERIF = "이 진주는, 붓질 두 번입니다. 가장 작은 것이 사실은 주인공. 가까이서는 점, 멀리서는 사람. 명화 한 점, 가까이서 읽어 드립니다. 오늘의 작품 무료로 보기 → 12"
SANS = "매일 새 작품 이제 파도 사이 멀리 작은 후지산을 찾아보십시오. 가까이서는 점을, 멀리서는 사람을 보며 가장 유명한 진주를 가까이 들여다보십시오. 윤곽조차 없이 아래쪽 흰 깃의 반사광과 위쪽의 밝은 점 하나로만 이루어져 있습니다. 0123456789 / 오늘의 작품 무료로 보기 → QURATOR 도슨트 해설 158점"
os.makedirs('/tmp/claude-0', exist_ok=True)
c = TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc')
f = [x for x in c.fonts if 'KR' in x['name'].getDebugName(1)][0]; f.save('/tmp/claude-0/_kr.otf')
subprocess.run(['pyftsubset', '/tmp/claude-0/_kr.otf', '--text=' + SERIF + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ·', '--output-file=assets/fonts/serif-kr-semibold-subset.otf', '--layout-features=*'], check=True)
need = set(ord(ch) for ch in SANS)
src = glob.glob('/tmp/claude-0/fs/fontsource-ibm-plex-sans-kr-*/package/files/')[0]
files = [f for f in glob.glob(src + 'ibm-plex-sans-kr-*-500-normal.woff2') if need & set(TTFont(f).getBestCmap())]
parts = []
for i, f in enumerate(files):
    o = f'/tmp/claude-0/_p{i}.ttf'
    subprocess.run(['pyftsubset', f, '--text=' + SANS, '--output-file=' + o, '--flavor=', '--layout-features=*'], check=True); parts.append(o)
subprocess.run(['pyftmerge'] + parts + ['--output-file=/tmp/claude-0/_plex.ttf'], check=True)
subprocess.run(['pyftsubset', '/tmp/claude-0/_plex.ttf', '--text=' + SANS, '--flavor=woff2', '--output-file=assets/fonts/plex-sans-kr-500-subset.woff2'], check=True)
shutil.copy('/home/claude/qurator/ads/video/2026-12-15-kandinsky/assets/fonts/ibm-plex-mono-latin-500-normal.woff2', 'assets/fonts/')
shutil.copy('/home/claude/qurator/ads/video/2026-12-15-kandinsky/assets/fonts/LICENSES.txt', 'assets/fonts/')
cm = TTFont('assets/fonts/plex-sans-kr-500-subset.woff2').getBestCmap(); print('missing sans:', [c for c in SANS if ord(c) not in cm and c != ' '])
cm = TTFont('assets/fonts/serif-kr-semibold-subset.otf').getBestCmap(); print('missing serif:', [c for c in SERIF if ord(c) not in cm and c != ' '])
