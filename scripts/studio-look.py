"""Gives Matt's phone photos the site's "cookbook studio" look, the same way every time.

Soft, bright and warm, like food shot under big diffused studio lights:
- turned upright, with the phone's hidden data (time, camera, location) left out
- colors balanced off the neutral things in the shot (pans, plates, onions), then warmed a touch
- levels stretched, shadows opened up, highlights rolled off gently so nothing glares
- dull colors lifted more than bright ones, so carrots and tomatoes don't turn neon
- a little extra local detail, fine sharpening, and softly darkened edges

    python3 scripts/studio-look.py <photo from the phone> public/images/<name>.jpg [--trim 3]

--trim cuts that percent off every edge first (handy when the counter shows around a pan).
--crop L,T,R,B keeps just that box, in percent of the width and height
         (for example --crop 0,26,88,97 to zoom in on a skillet).
"""
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps

# The look, in one place so every photo matches
LONG_SIDE = 2000  # largest size the site needs
LEVELS = (0.4, 99.6)  # percent of pixels allowed to sit at pure black / pure white
WARMTH = 0.035  # warm shift after balancing (red up, blue down)
SHADOW_LIFT = 0.10  # opens up dark areas for the soft studio feel
HIGHLIGHT_ROLLOFF = 0.10  # eases the brightest areas down
BRIGHTNESS = 0.05  # overall exposure lift
VIBRANCE = 0.30  # boosts dull colors more than strong ones
CLARITY = 0.18  # local contrast for texture
VIGNETTE = 0.22  # how dark the corners get (0 = none)


def load(path, trim, crop=None):
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if crop:
        l, t, r, b = crop
        img = img.crop((round(img.width * l / 100), round(img.height * t / 100), round(img.width * r / 100), round(img.height * b / 100)))
    if trim:
        dx, dy = round(img.width * trim / 100), round(img.height * trim / 100)
        img = img.crop((dx, dy, img.width - dx, img.height - dy))
    scale = min(1, LONG_SIDE / max(img.size))
    if scale < 1:
        img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    return img


def balance(rgb):
    """Make the neutral parts of the photo (low color, mid brightness) come out grey, then warm slightly."""
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    lum = rgb.mean(axis=2)
    neutral = ((mx - mn) < 0.10) & (lum > 0.25) & (lum < 0.92)
    if neutral.sum() > rgb.shape[0] * rgb.shape[1] * 0.01:
        means = rgb[neutral].mean(axis=0)
        gains = means.mean() / np.clip(means, 1e-3, None)
        gains = 1 + (gains - 1) * 0.7  # most of the way, not all
        rgb = rgb * gains
    rgb = rgb * np.array([1 + WARMTH, 1 + WARMTH * 0.25, 1 - WARMTH])
    return np.clip(rgb, 0, 1)


def levels(rgb):
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    lo, hi = np.percentile(lum, LEVELS)
    return np.clip((rgb - lo) / max(hi - lo, 1e-3), 0, 1)


def tone(rgb):
    x = rgb
    x = x + SHADOW_LIFT * (1 - x) * x * (1 - x) * 4 * (x < 0.5)  # lift lower half
    x = x - HIGHLIGHT_ROLLOFF * (x ** 4) * (1 - x) * 4  # ease the top end
    x = x + BRIGHTNESS * np.sin(np.pi * x)  # brighten mids, leave black and white alone
    return np.clip(x, 0, 1)


def vibrance(rgb):
    mx, mn = rgb.max(axis=2, keepdims=True), rgb.min(axis=2, keepdims=True)
    sat = (mx - mn) / np.clip(mx, 1e-3, None)
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    amount = VIBRANCE * (1 - sat)  # less boost where color is already strong
    out = lum[..., None] + (rgb - lum[..., None]) * (1 + amount)
    return np.clip(out, 0, 1)


def finish(img):
    w, h = img.size
    img = img.filter(ImageFilter.UnsharpMask(radius=max(w, h) // 90, percent=round(CLARITY * 100), threshold=2))
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=3))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    fade = 1 - VIGNETTE * np.clip((d - 0.45) / 0.55, 0, 1) ** 1.6
    arr = np.asarray(img).astype(np.float32) * fade[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    src, dst = args[0], args[1]
    trim = float(args[args.index("--trim") + 1]) if "--trim" in args else 0
    crop = [float(v) for v in args[args.index("--crop") + 1].split(",")] if "--crop" in args else None
    img = load(src, trim, crop)
    rgb = np.asarray(img).astype(np.float32) / 255
    rgb = vibrance(tone(levels(balance(rgb))))
    out = finish(Image.fromarray((rgb * 255 + 0.5).astype(np.uint8)))
    out.save(dst, "JPEG", quality=86, optimize=True, progressive=True)  # no EXIF is written
    print(f"{dst}: {out.width}x{out.height}")


if __name__ == "__main__":
    main()
