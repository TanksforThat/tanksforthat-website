"""Restores the two drone films (yard flyover, Chieftain orbit) with Real-ESRGAN's small general model, then packs them.
Those clips are compressed 720p. The model (realesr-general-x4v3, BSD 3-Clause, github.com/xinntao/Real-ESRGAN) cleans the compression and
sharpens edges; it runs on the processor through onnxruntime, about 3 to 6 seconds a frame.
  python3 sharpen.py weights | orbit | yard | pack | pack_orbit | pack_yard
Yard frames come from work/yd/fr/NNN.png (graded, 1280 x 720): cut from the owner's drone export by media.py's yard(), or from the published sheets.
Frames land in work/sharp. pack writes site/yard and site/orbit: YARD and ORBIT in ui.js must match."""
import collections, os, pickle, subprocess, sys, tempfile, urllib.request, zipfile
import numpy as np
from PIL import Image, ImageFilter

W = '/home/user/tanksforthat-website/work/'
OUT = W + 'sharp/'
SITE = '/home/user/tanksforthat-website/site/'
NET = OUT + 'general.onnx'
URL = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth'
# the first take is the owner's 1080p original, used as it is; the second is a compressed 720p copy, so it is restored
TAKES = (('1792266841424-1080.mov', 1.9, 16.6, 100, 0), ('ebbe9809-1792264612105.mp4', 7.2, 15.0, 52, 1))
MIX, BAND, YARD_N = 8, (0, 370, 720, 850), 135        # BAND is on a 720-pixel-wide frame


def weights():
    """PyTorch weights to ONNX without PyTorch. The unpickler accepts tensors only."""
    from onnx import TensorProto as T, helper as H, numpy_helper as N, save
    os.makedirs(OUT, exist_ok=True)
    p = OUT + 'general.pth'
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p)
    z = zipfile.ZipFile(p)
    root = z.namelist()[0].split('/')[0]

    class U(pickle.Unpickler):
        def find_class(self, m, n):
            if (m, n) == ('collections', 'OrderedDict'):
                return collections.OrderedDict
            if n == '_rebuild_tensor_v2':
                return lambda st, off, size, stride, *a: np.lib.stride_tricks.as_strided(st[off:], size, [x * 4 for x in stride]).copy()
            if n == 'FloatStorage':
                return 'f4'
            raise pickle.UnpicklingError((m, n))

        def persistent_load(self, i):
            return np.frombuffer(z.read(f'{root}/data/{i[2]}'), i[1])
    d = U(z.open(root + '/data.pkl')).load()
    d = d.get('params', d)
    nodes, ini, x = [], [], 'x'
    for i in sorted({int(k.split('.')[1]) for k in d}):
        w = d[f'body.{i}.weight']
        if w.ndim == 4:
            ini += [N.from_array(w, f'w{i}'), N.from_array(d[f'body.{i}.bias'], f'b{i}')]
            nodes.append(H.make_node('Conv', [x, f'w{i}', f'b{i}'], [f'h{i}'], pads=[1] * 4, kernel_shape=[3, 3]))
        else:
            ini.append(N.from_array(w.reshape(-1, 1, 1), f's{i}'))
            nodes.append(H.make_node('PRelu', [x, f's{i}'], [f'h{i}']))
        x = f'h{i}'
    ini.append(N.from_array(np.array([1, 1, 4, 4], 'f4'), 'sc'))
    nodes += [H.make_node('DepthToSpace', [x], ['up'], blocksize=4, mode='CRD'),
              H.make_node('Resize', ['x', '', 'sc'], ['base'], mode='nearest', nearest_mode='floor', coordinate_transformation_mode='asymmetric'),
              H.make_node('Add', ['up', 'base'], ['y'])]
    g = H.make_graph(nodes, 'g', [H.make_tensor_value_info('x', T.FLOAT, [1, 3, None, None])], [H.make_tensor_value_info('y', T.FLOAT, None)], ini)
    m = H.make_model(g, opset_imports=[H.make_opsetid('', 16)])
    m.ir_version = 8
    save(m, NET)


def restorer():
    import onnxruntime
    s = onnxruntime.InferenceSession(NET, providers=['CPUExecutionProvider'])

    def up(a, size, path):
        if not os.path.exists(path):
            y = s.run(None, {'x': np.asarray(a.convert('RGB'), 'f4').transpose(2, 0, 1)[None] / 255})[0][0]
            Image.fromarray((y.transpose(1, 2, 0).clip(0, 1) * 255 + .5).astype('u1')).resize(size, Image.LANCZOS).save(path)
    return up


def orbit():
    os.makedirs(OUT + 'orbit', exist_ok=True)
    up = restorer()
    for k, (src, t0, t1, n, soft) in enumerate(TAKES):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', W + 'uploads/' + src,
                            '-vf', f'fps={n / (t1 - t0):.6f}', d + '/%03d.png'], check=True)
            m = len(os.listdir(d))
            for i in range(n):
                a, p = Image.open(f'{d}/{min(i + 1, m):03d}.png').convert('RGB'), f'{OUT}orbit/{k}_{i:03d}.png'
                a = a.crop([v * a.width // 720 for v in BAND])
                if soft:
                    up(a, (1200, 800), p)
                else:
                    a.resize((1200, 800), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 45, 2)).save(p)


def yard():
    os.makedirs(OUT + 'yard', exist_ok=True)
    up = restorer()
    for i in range(YARD_N):
        up(Image.open(f'{W}yd/fr/{i:03d}.png'), (1664, 936), f'{OUT}yard/{i:03d}.png')


def yard_plain():
    """The yard frames without the restorer: enlarged plainly with a light sharpen. The restorer drew hard painted edges on this clip, which reads as damage; soft but natural is better."""
    from PIL import ImageFilter
    os.makedirs(OUT + 'yard', exist_ok=True)
    for i in range(YARD_N):
        Image.open(f'{W}yd/fr/{i:03d}.png').convert('RGB').resize((1664, 936), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 45, 2)).save(f'{OUT}yard/{i:03d}.png')


def pack():
    pack_orbit()
    pack_yard()


rd = lambda p: Image.open(OUT + p).convert('RGB')


def pack_orbit():
    from sheets import pack as sheets, proxy
    a, b = ([rd(f'orbit/{k}_{i:03d}.png') for i in range(t[3])] for k, t in enumerate(TAKES))
    f = a[:-MIX] + [Image.blend(a[len(a) - MIX + i], b[i], (i + 1) / (MIX + 1)) for i in range(MIX)] + b[MIX:]
    print('orbit', len(f), sheets(f, lambda s: f'{SITE}orbit/{s:02d}.webp', 6, 3, 60) >> 10, 'KB', proxy(f, SITE + 'orbit/lo.webp', (180, 120), 12, 58) >> 10)


def pack_yard():
    from sheets import pack as sheets, proxy
    f = [rd(f'yard/{i:03d}.png') for i in range(YARD_N)]
    print('yard d', sheets(f, lambda s: f'{SITE}yard/d/{s:02d}.webp', 6, 3, 58) >> 10, 'KB', proxy(f, SITE + 'yard/lo.webp', (160, 90), 15, 45) >> 10)
    f = [x.resize((960, 540), Image.LANCZOS) for x in f]
    print('yard m', sheets(f, lambda s: f'{SITE}yard/m/{s:02d}.webp', 9, 3, 56) >> 10, 'KB')


if __name__ == '__main__':
    for w in sys.argv[1:]:
        {'weights': weights, 'orbit': orbit, 'yard': yard, 'yard_plain': yard_plain, 'pack': pack, 'pack_orbit': pack_orbit, 'pack_yard': pack_yard}[w]()
