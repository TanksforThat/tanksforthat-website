"""Puddle shapes and a sky reflection taken from the owner's own photo (IMG_4009)."""
import numpy as np
from PIL import Image, ImageFilter
T = '/home/user/tanksforthat-website/site/tank/'
U = '/home/user/tanksforthat-website/work/uploads/e6018eca-image.jpg'
rng = np.random.default_rng(7)


def noise(w, h, c):
    return np.array(Image.fromarray(rng.random((c * 2, c)).astype('f4')).resize((w, h), Image.BICUBIC))


def shape(i, w=300, h=420):
    y, x = np.mgrid[0:h, 0:w]
    u = (x - w / 2) / (w * .40)
    v = (y - h / 2) / (h * .42)
    n = .55 * noise(w, h, 3) + .3 * noise(w, h, 6) + .15 * noise(w, h, 14) - .5
    d = np.sqrt(u * u + v * v) + n * 1.15
    a = np.clip((.93 - d) / .11, 0, 1) ** .8
    wet = np.clip((1.22 - d) / .32, 0, 1) ** 1.3
    m = Image.fromarray((a * 255).astype('u1')).filter(ImageFilter.GaussianBlur(.8))
    Image.merge('LA', (Image.new('L', (w, h), 255), m)).save(T + f'puddle-{i}.webp', quality=80, alpha_quality=85, method=6)
    rgb = np.zeros((h, w, 4), 'u1')
    rgb[..., :3] = (30, 19, 11)
    rgb[..., 3] = (wet * 120).astype('u1')
    Image.fromarray(rgb).filter(ImageFilter.GaussianBlur(5)).save(T + f'puddle-wet-{i}.webp', quality=70, alpha_quality=80, method=6)


for i in range(3):
    shape(i)
im = Image.open(U).convert('RGB')
s = im.crop((520, 0, 1000, 250)).resize((480, 520), Image.LANCZOS)
a = np.array(s).astype('f4')
a = np.concatenate([a, a[::-1]], 0)  # mirrored: tiles vertically without a seam
g = a.mean(2, keepdims=True)
a = (a * .6 + g * .4 - 150) * .85 + 150  # greyer
a = a * .40 + np.array([70, 54, 38], 'f4') * .42
Image.fromarray(a.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.5)).resize((240, 520)).save(T + 'puddle-sky.webp', quality=78, method=6)
print('puddles ok')
