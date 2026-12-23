"""Media for the interface layer: the yard flyover frames, the Abbot yard photo, the fonts.
Sources are the owner's uploads (drone export, photographs). Run once; build.py only reads the outputs."""
import os, subprocess, glob, shutil
from PIL import Image, ImageEnhance, ImageFilter

UP = '/home/user/tanksforthat-website/work/uploads/'
D = '/home/user/tanksforthat-website/site/'
H = os.path.dirname(os.path.abspath(__file__)) + '/'
TMP = '/home/user/tanksforthat-website/work/yard/'
# The flyover is two continuous takes from the drone export, joined by a dissolve: an orbit over the rows, then a slow drift
# looking straight down. The takes are bounded by whip transitions and a cut to black, found frame by frame.
SHOTS = ((9.35, 21.05, 95), (57.65, 69.70, 48))     # start s, end s, frames taken (the drift is slow, so it needs fewer)
MIX = 8                                              # frames of dissolve between the takes
N = sum(q[2] for q in SHOTS) - MIX * (len(SHOTS) - 1)   # 135 frames on the page: ui.js YARD.n
LO, LO_COLS = (160, 90), 15                          # proxy tile, frames in a proxy row: ui.js YARD.lo
# tier, frame size, quality, frames in a sheet, sheet columns: ui.js YARD. The drone export is 1280 x 720, so the wide tier is
# the footage at its own size; six to a sheet keeps a decoded sheet near 22 MB. Dense footage: quality buys little.
SIZES = (('d', (1280, 720), 40, 6, 3), ('m', (768, 432), 42, 9, 3))


def yard():
    from sheets import pack, proxy
    os.makedirs(TMP, exist_ok=True)
    src = UP + '64a1dde6-dji_export_20230407_201448_1680894888260_editor.mp4'
    takes = []
    for k, (t0, t1, n) in enumerate(SHOTS):
        fs = [f'{TMP}s{k}_{n}_{i:03d}.png' for i in range(1, n + 1)]
        if not all(os.path.exists(f) for f in fs):
            for f in glob.glob(f'{TMP}s{k}_{n}_*.png'):
                os.remove(f)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-t', str(t1 - t0), '-i', src,
                            '-vf', f'fps={n}/{t1 - t0}', '-frames:v', str(n), f'{TMP}s{k}_{n}_%03d.png'], check=True)
        assert all(os.path.exists(f) for f in fs), (k, len(glob.glob(f'{TMP}s{k}_{n}_*.png')))
        takes.append(fs)

    def grade(f):
        a = Image.open(f).convert('RGB')
        a = ImageEnhance.Contrast(a).enhance(1.06)
        return ImageEnhance.Color(a).enhance(0.94)
    full = [grade(f) for f in takes[0]]
    for fs in takes[1:]:
        nxt = [grade(f) for f in fs]
        for j in range(MIX):                              # the old take runs on underneath while the new one fades up
            full[len(full) - MIX + j] = Image.blend(full[len(full) - MIX + j], nxt[j], (j + 1) / (MIX + 1))
        full += nxt[MIX:]
    assert len(full) == N, (len(full), N)
    for k in 'dm':
        os.makedirs(D + 'yard/' + k, exist_ok=True)
    for f in glob.glob(D + 'yard/*/*.webp') + glob.glob(D + 'yard/*.webp'):
        os.remove(f)
    tot = {}
    for k, size, q, per, cols in SIZES:
        fr = [a if a.size == size else a.resize(size, Image.LANCZOS) for a in full]
        tot[k] = pack(fr, lambda s, k=k: f'{D}yard/{k}/{s:02d}.webp', per, cols, q)
    lo = proxy(full, D + 'yard/lo.webp', LO, LO_COLS, 45)
    print('yard', N, 'frames;', {k: round(v / 1e6, 2) for k, v in tot.items()}, 'MB; proxy', lo // 1024, 'KB; files',
          len(glob.glob(D + 'yard/*/*.webp')) + 1)


def abbot():
    a = Image.open(UP + '1e144b1d-image.jpg').convert('RGB')          # 640x480, the green Abbot in the yard
    a = a.resize((1280, 960), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=3))
    a.save(D + 'images/abbot-yard.jpeg', quality=84, optimize=True, progressive=True)
    print('abbot', os.path.getsize(D + 'images/abbot-yard.jpeg') // 1024, 'KB')


def fonts():
    S = '/home/user/tanksforthat-website/work/fonts/'
    os.makedirs(H + 'fonts', exist_ok=True)
    for src, dst in (('BigShouldersDisplay-800-832b15.woff2', 'bigshoulders-display.woff2'),
                     ('BigShouldersStencilDisplay-800-fca8de.woff2', 'bigshoulders-stencil.woff2'),
                     ('IBMPlexMono-400-*.woff2', 'plexmono-400.woff2'), ('IBMPlexMono-500-*.woff2', 'plexmono-500.woff2')):
        f = glob.glob(S + src)
        assert len(f) == 1, (src, f)
        shutil.copy(f[0], H + 'fonts/' + dst)
        print('font', dst, os.path.getsize(H + 'fonts/' + dst))


if __name__ == '__main__':
    import sys
    for f in (sys.argv[1:] or ['yard', 'abbot', 'fonts']):
        {'yard': yard, 'abbot': abbot, 'fonts': fonts}[f]()
