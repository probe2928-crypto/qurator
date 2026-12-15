"""글꼴 부분집합 (연출아 2026-12-15): 화면 글자만 남긴다. 명조 = Noto Serif CJK KR(앱의 Noto Serif KR과 같은 디자인), 산스 = IBM Plex Sans KR 500(앱 몰입 모드 자막 .im-t와 같은 글꼴, @fontsource)."""
import glob, os, subprocess
from fontTools.ttLib import TTCollection, TTFont
SERIF = "칸딘스키는 색이 음악처럼 칸딘스키 탄생 160년 이 그림, 소리가 들리나요? 들으면, 다르게 보입니다. 칸딘스키 160년, 추상으로 가는 13점 특집 무료로 읽기 →"
SANS = "눈동자 같은 고리가 곧고 휘어진 선이 엇갈리며 · QURATOR AI 도슨트가 이 그림을 읽어 줍니다 해설 듣기 숨을 고르는 쉼표처럼 느껴집니다. 사방으로 튀어 나갑니다. 엇갈리며 박자를 만들어 냅니다. 숨을 고르는 쉼표처럼 칸딘스키는 색이 음악처럼 마음을 직접 울린다고 믿었습니다. 0123456789 / AI 도슨트 음성 QURATOR"
def ttc_kr(path, out):
    c = TTCollection(path)
    f = [x for x in c.fonts if 'KR' in x['name'].getDebugName(1)][0]
    f.save('/tmp/claude-0/_kr.otf')
    subprocess.run(['pyftsubset', '/tmp/claude-0/_kr.otf', '--text=' + SERIF + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ·', '--output-file=' + out, '--layout-features=*'], check=True)
os.makedirs('/tmp/claude-0', exist_ok=True)
ttc_kr('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc', 'assets/fonts/serif-kr-semibold-subset.otf')
ttc_kr('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 'assets/fonts/serif-kr-bold-subset.otf')
# Plex Sans KR: fontsource splits by unicode-range; merge the needed glyphs into one woff2
need = set(ord(ch) for ch in SANS)
src = '/home/claude/scratch/fs/package/files/'
files = [f for f in glob.glob(src + 'ibm-plex-sans-kr-*-500-normal.woff2') if need & set(TTFont(f).getBestCmap())]
print(len(files), 'subset files')
parts = []
for i, f in enumerate(files):
    o = f'/tmp/claude-0/_p{i}.ttf'
    subprocess.run(['pyftsubset', f, '--text=' + SANS, '--output-file=' + o, '--flavor=', '--layout-features=*'], check=True)
    parts.append(o)
subprocess.run(['pyftmerge'] + parts + ['--output-file=/tmp/claude-0/_plex.ttf'], check=True)
subprocess.run(['pyftsubset', '/tmp/claude-0/_plex.ttf', '--text=' + SANS, '--flavor=woff2', '--output-file=assets/fonts/plex-sans-kr-500-subset.woff2'], check=True)
cm = TTFont('assets/fonts/plex-sans-kr-500-subset.woff2').getBestCmap()
print('missing sans:', [c for c in SANS if ord(c) not in cm and c != ' '])
for p in ['assets/fonts/serif-kr-semibold-subset.otf']:
    cm = TTFont(p).getBestCmap(); print('missing serif:', [c for c in SERIF if ord(c) not in cm and c != ' '])
