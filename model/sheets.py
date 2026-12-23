"""Pack film frames into sheets for the page's sequence player (tkSequence in stage.js).

The artifact may hold at most 512 files, so a film is stored several frames to a file. Each sheet holds `per` frames in
`cols` columns, row-major. Every frame sits in a cell with a `pad`-pixel border that repeats the frame's own edge, so lossy
filtering and scaled drawing never pull in the neighbouring frame. The proxy is one small image holding every frame, which
the page shows for any frame whose sharp sheet has not been decoded yet."""
import os
from PIL import Image

PAD = 4     # stage.js TK_PAD must match


def cell(a, pad=PAD):
    if not pad:
        return a
    w, h = a.size
    c = Image.new('RGB', (w + 2 * pad, h + 2 * pad))
    c.paste(a, (pad, pad))
    c.paste(a.crop((0, 0, w, 1)).resize((w, pad)), (pad, 0))
    c.paste(a.crop((0, h - 1, w, h)).resize((w, pad)), (pad, h + pad))
    c.paste(c.crop((pad, 0, pad + 1, h + 2 * pad)).resize((pad, h + 2 * pad)), (0, 0))
    c.paste(c.crop((w + pad - 1, 0, w + pad, h + 2 * pad)).resize((pad, h + 2 * pad)), (w + pad, 0))
    return c


def pack(frames, name, per, cols, q, pad=PAD):
    """frames: equally sized RGB images. name: sheet index -> file path. Returns the bytes written."""
    rows = -(-per // cols)
    n = len(frames)
    w, h = frames[0].size
    tot = 0
    for s in range(-(-n // per)):
        sheet = Image.new('RGB', ((w + 2 * pad) * cols, (h + 2 * pad) * rows))
        for t in range(per):
            j = min(n - 1, s * per + t)                    # a short last sheet repeats the final frame
            sheet.paste(cell(frames[j], pad), ((t % cols) * (w + 2 * pad), (t // cols) * (h + 2 * pad)))
        p = name(s)
        sheet.save(p, 'WEBP', quality=q, method=6)
        tot += os.path.getsize(p)
    return tot


def proxy(frames, path, size, cols, q, pad=PAD):
    """One image with every frame at `size`, `cols` to a row. Returns the bytes written."""
    n = len(frames)
    rows = -(-n // cols)
    w, h = size
    sheet = Image.new('RGB', ((w + 2 * pad) * cols, (h + 2 * pad) * rows))
    for j, a in enumerate(frames):
        sheet.paste(cell(a.resize(size, Image.LANCZOS), pad), ((j % cols) * (w + 2 * pad), (j // cols) * (h + 2 * pad)))
    sheet.save(path, 'WEBP', quality=q, method=6)
    return os.path.getsize(path)
