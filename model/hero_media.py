"""Turntable frames (turn_*.py) -> site sheets for a star vehicle: hero_media.py <frames dir> <site folder name>. HERO_VEH in hero.js must match."""
import glob, os, sys
from PIL import Image
from sheets import pack, proxy
src, name = sys.argv[1:3]
out = os.environ.get('TF_SITE', '/home/user/tanksforthat-website/site/') + name
F = [Image.open(p).convert('RGB') for p in sorted(glob.glob(src + '/t*.png'))]
assert len(F) == 72 and all(a.size == (1280, 720) for a in F), len(F)
for d in 'dm': os.makedirs(f'{out}/{d}', exist_ok=True)
d = pack(F, lambda s: f'{out}/d/{s:02d}.webp', 6, 3, 80)
m = pack([a.resize((768, 432), Image.LANCZOS) for a in F], lambda s: f'{out}/m/{s:02d}.webp', 9, 3, 80)
print('desktop', d // 1024, 'KB; phone', m // 1024, 'KB; stand-in', proxy(F, f'{out}/lo.webp', (192, 108), 12, 62) // 1024, 'KB')
