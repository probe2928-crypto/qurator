#!/bin/bash
# 심사용 시트: 1초 간격(0..16 + 마지막 프레임) + 2fps. usage: src/sheet.sh out.mp4 tag [extra seconds...]
set -e
V=$1; T=$2; shift 2; D=/tmp/claude-0/sheets/$T; rm -rf $D; mkdir -p $D
for s in $(seq 0 $(python3 -c "import sys;print(int(float(sys.argv[1])))" $(ffprobe -v error -show_entries format=duration -of csv=p=0 $V))) $(python3 -c "import sys;print(round(float(sys.argv[1])-0.034,3))" $(ffprobe -v error -show_entries format=duration -of csv=p=0 $V)) "$@"; do ffmpeg -loglevel error -y -ss $s -i $V -frames:v 1 -vf scale=270:-1 $D/s_$(printf "%06.3f" $s).png; done
python3 - "$D" "$T" <<'PY'
import sys,glob
from PIL import Image,ImageDraw
d,t=sys.argv[1],sys.argv[2]
fs=sorted(glob.glob(d+'/s_*.png'))
ims=[Image.open(f) for f in fs]; w,h=ims[0].size; cols=10
rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*(w+6),rows*(h+30)),'white'); dr=ImageDraw.Draw(S)
for i,(f,im) in enumerate(zip(fs,ims)):
    x=(i%cols)*(w+6); y=(i//cols)*(h+30); S.paste(im,(x,y+26)); dr.text((x+4,y+6),f.split('s_')[1][:-4]+'s',fill='black')
S.save(f'/tmp/claude-0/sheets/sheet-1s-{t}.jpg',quality=88)
PY
# 2fps sheet from exact seeks (0.0, 0.5, 1.0 …): the fps filter samples between frames
D2=$D/2fps; mkdir -p $D2; i=0
for s in $(python3 -c "import sys;d=float(sys.argv[1]);print(' '.join(str(k/2) for k in range(int(d*2)+1) if k/2<d))" $(ffprobe -v error -show_entries format=duration -of csv=p=0 $V)); do ffmpeg -loglevel error -y -ss $s -i $V -frames:v 1 -vf scale=160:-1 $D2/$(printf "%03d" $i).png; i=$((i+1)); done
ffmpeg -loglevel error -y -framerate 1 -i $D2/%03d.png -vf tile=11x3 -frames:v 1 /tmp/claude-0/sheets/sheet-2fps-$T.jpg
echo /tmp/claude-0/sheets/sheet-1s-$T.jpg /tmp/claude-0/sheets/sheet-2fps-$T.jpg
