"""Pack the rendered parking frames for the site's sheet player (tkSheets in stage.js).
The artifact may hold at most 512 files, so the frames go four to a sheet (2 x 2, row-major, each in a padded cell) in
finale/NN.webp, plus finale/lo.webp: a small copy of every frame in one grid, which the page shows while a sharp sheet is
still decoding.
Usage: python3 finale_pack.py <folder of fNN.png> <frame count>   (stage.js FIN must match: n, per, cols, lo)"""
import os, sys, glob
from PIL import Image
from sheets import pack, proxy

SRC = sys.argv[1].rstrip('/') + '/'
N = int(sys.argv[2])
D = os.environ.get('TF_SITE', '/home/user/tanksforthat-website/site/') + 'finale/'
W, H, PER, COLS = 1440, 810, 4, 2          # frame size, frames in a sheet, sheet columns
LO, LO_COLS = (192, 108), 10               # proxy tile and frames in a proxy row (a decoded proxy is about 9 MB)
Q, Q_LO = 80, 60

need = [f'{SRC}f{i:02d}.png' for i in range(N)]
miss = [p for p in need if not os.path.exists(p)]
assert not miss, ('missing frames', miss[:5], len(miss))
frames = []
for p in need:
    a = Image.open(p).convert('RGB')
    assert a.size == (W, H), (p, a.size)
    frames.append(a)
os.makedirs(D, exist_ok=True)
for f in glob.glob(D + '*.webp'):
    os.remove(f)
tot = pack(frames, lambda s: f'{D}{s:02d}.webp', PER, COLS, Q)
lo = proxy(frames, D + 'lo.webp', LO, LO_COLS, Q_LO)
print('finale', N, 'frames in', -(-N // PER), 'sheets', tot // 1024, 'KB; proxy', lo // 1024, 'KB; files', len(glob.glob(D + '*.webp')))
