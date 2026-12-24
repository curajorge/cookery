"""Render one twelve-second activity sweep with no audio track."""
from pathlib import Path
from subprocess import Popen, PIPE
from math import exp
width, height, fps = 640, 64, 24
with Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s',f'{width}x{height}','-r',str(fps),'-i','-','-an','-c:v','libx264',
            '-pix_fmt','yuv420p','-profile:v','baseline','-movflags','+faststart',
            str(Path(__file__).with_name('activity.mp4'))],stdin=PIPE) as ff:
    for frame in range(fps*12):
        row = bytearray()
        for x in range(width):
            d = (width*frame/(fps*12)-x) % width
            glow = exp(-d/65)
            base = (141,152,146) if x%53<2 else (51,68,65)
            row.extend(round(a+(b-a)*glow) for a,b in zip(base,(255,211,135)))
        ff.stdin.write(row*height)
    ff.stdin.close()
    if ff.wait(): raise SystemExit('Video encoding failed')
