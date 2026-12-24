#!/bin/bash
set -eu
umask 077
out=$(mktemp -d)
echo "Private build in $out"
cd "$(dirname "$0")"
cp -r webos "$out/app"
cd "$out/app"
python3 - <<'PY'
import ipaddress,os,pathlib
ip=ipaddress.IPv4Address(os.environ['CHEF_HOST'])
if not ip.is_private:raise ValueError('Use a LAN address')
p=pathlib.Path('index.html')
p.write_text(p.read_text().replace('LAPTOP_HOST',str(ip)))
PY
magick -size 80x80 xc:'#102023' -stroke '#cbad77' -strokewidth 4 -fill none -draw 'roundrectangle 15,33 65,62 8,8 line 9,32 71,32 line 31,22 49,22 line 40,22 40,32' icon.png
ffmpeg -loglevel error -f lavfi -i "nullsrc=size=640x360:rate=24:duration=24,geq=lum='24+4*sin(2*PI*(X/W+N/576))+3*cos(2*PI*(Y/H-N/576))+3*cos(2*PI*(X/W+Y/H+N/288))':cb=130:cr=126" -an -c:v libx264 -preset fast -crf 17 -profile:v main -pix_fmt yuv420p -movflags +faststart tide.mp4
ares-package -c .
ares-package -o "$out" .
