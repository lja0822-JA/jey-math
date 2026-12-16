# Remove the flat green background, crop all looks with one shared box (same scale), save small transparent WebP.
import pathlib, numpy as np
from PIL import Image
root = pathlib.Path(__file__).parent; out = root / "out"; out.mkdir(exist_ok=True)
files = sorted((root / "raw").glob("*.png"))
def key(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)                      # how "green-screen" a pixel is
    alpha = np.clip(1 - (spill - 25) / 70, 0, 1)      # >95 → fully transparent, <25 → opaque
    a[..., 1] = np.where(spill > 0, np.maximum(r, b) + np.minimum(spill, 0) , g)  # despill edges
    return np.dstack([a, alpha * 255]).astype(np.uint8)
imgs = {p.stem: key(p) for p in files}
box = None
for k, a in imgs.items():
    ys, xs = np.where(a[..., 3] > 40)
    b = [xs.min(), ys.min(), xs.max(), ys.max()]
    box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
m = 12; box = [max(box[0]-m, 0), max(box[1]-m, 0), min(box[2]+m, 1023), min(box[3]+m, 1535)]
print("shared box", box)
for k, a in imgs.items():
    im = Image.fromarray(a, "RGBA").crop(box)
    im = im.resize((320, round(320 * im.height / im.width)), Image.LANCZOS)
    im.save(out / f"{k}.webp", "WEBP", quality=88, method=6)
    print(k, im.size, (out / f"{k}.webp").stat().st_size // 1024, "KB")
