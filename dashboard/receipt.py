"""Estimate playback progress using one-second segments and TV media time."""
import re
import sys
import time
from pathlib import Path

segments = set()
board = anchor = first = latest = None
path = Path(sys.argv[1])
for line in path.open():
    chunk = re.search(r'TV segment /live(\d+)\.ts', line)
    if chunk:
        latest = int(chunk[1])
        segments.add(latest)
        if first is None:
            first = latest
    layout = re.search(r'board=(\d+)&at=(\d+)&beef=(\d)&tasks=(\d+)&timers=(\d+)', line)
    if layout:
        board = layout.groups()
        after = latest
    clock = re.search(r'hls=(playing|pulse)&sec=([\d.]+)', line)
    if clock and first is not None:
        seconds = float(clock[2])
        if anchor is None or seconds < previous:
            anchor = first - int(seconds) if anchor is None else latest - 3 - int(seconds)
        previous = seconds
        estimate = anchor + int(seconds)
        last_download = latest
if board and anchor is not None and after is not None:
    target = after + 5
    print('Revision %s at %s, beef %s, checked %s, timers %s' % board)
    print('TV downloaded through', latest, 'at last pulse', last_download)
    print('Media time', previous, 'estimated playing segment', estimate)
    print('Playback likely passed revision' if target in segments and estimate >= target and estimate in segments and time.time()-latest<20 else 'Await fresh playback evidence')
else:
    print('Waiting for renderer and TV receipts')
