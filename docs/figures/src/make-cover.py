"""Cover background for DOCKXI-SRS: dock row of folder icons lit from the top-left,
cast shadows, lifted centre folder, auto-hide pill. Output: 2550x3300 px (Letter @ 300 dpi).

Usage: python make-cover.py <out.png> <folder-icon.png>
  folder-icon.png sits beside this file: the folder of the app icon, exported from folder-icon.svg at 7x.
  Word needs it as JPEG: save with quality=90 and replace word/media/cover-bg.jpg in the .docx."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, DARK_END = 2550, 3300, 1980
PAPER = (247, 247, 245)


def lin_grad(w, h, top, bottom):
    t = np.linspace(0, 1, h)[:, None, None]
    g = np.array(top) * (1 - t) + np.array(bottom) * t
    return np.repeat(g, w, axis=1)


def rr_mask(size, box, radius, blur=0):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m


def paste_color(img, mask, rgb, alpha=1.0):
    layer = Image.new("RGB", img.size, rgb)
    m = mask.point(lambda v: int(v * alpha))
    img.paste(layer, (0, 0), m)


def tile(img, box, radius, top, bottom, shadow_off, shadow_blur, shadow_a, glow=0, rim_a=0.55):
    x0, y0, x1, y1 = box
    dx, dy = shadow_off
    paste_color(img, rr_mask(img.size, (x0 + dx, y0 + dy, x1 + dx, y1 + dy), radius, shadow_blur), (0, 0, 0), shadow_a)
    if glow:
        paste_color(img, rr_mask(img.size, (x0 - 40, y0 - 40, x1 + 40, y1 + 40), radius + 40, 90), (255, 255, 255), glow)
    w, h = x1 - x0, y1 - y0
    body = Image.fromarray(lin_grad(w, h, top, bottom).astype(np.uint8))
    m = rr_mask((w, h), (0, 0, w - 1, h - 1), radius)
    img.paste(body, (x0, y0), m)
    # rim light on the top edge (light comes from above-left)
    rim = Image.new("L", (w, h), 0)
    ImageDraw.Draw(rim).rounded_rectangle((0, 0, w - 1, h - 1), radius, outline=255, width=5)
    fade = Image.fromarray((np.linspace(1, 0, h)[:, None] ** 2 * 255).repeat(w, 1).astype(np.uint8))
    rim = Image.fromarray((np.array(rim) * (np.array(fade) / 255) * rim_a).astype(np.uint8))
    img.paste(Image.new("RGB", (w, h), (255, 255, 255)), (x0, y0), rim)


FOLDER = Image.open(sys.argv[2]).convert("RGBA")
FOLDER = FOLDER.crop(FOLDER.getbbox())


def folder(img, cx, bottom, width, light, shadow_off, shadow_blur, shadow_a, glow=0):
    """Paste the folder icon centred at cx with its base on `bottom`; `light` fades it into the stage."""
    h = round(width * FOLDER.height / FOLDER.width)
    ic = FOLDER.resize((width, h), Image.LANCZOS)
    r, g, b, a = ic.split()
    a = a.point(lambda v: 0 if v < 40 else (255 if v > 215 else round((v - 40) * 255 / 175)))  # crisp edges after upscale
    rgb = Image.merge("RGB", (r, g, b))
    a = a.point(lambda v: round(v * light))
    x0, y0 = cx - width // 2, bottom - h
    dx, dy = shadow_off
    sh = Image.new("L", img.size, 0); sh.paste(a, (x0 + dx, y0 + dy))
    paste_color(img, sh.filter(ImageFilter.GaussianBlur(shadow_blur)), (0, 0, 0), shadow_a)
    if glow:
        gl = Image.new("L", img.size, 0); gl.paste(a, (x0, y0))
        paste_color(img, gl.filter(ImageFilter.GaussianBlur(90)), (255, 214, 120), glow)
    img.paste(rgb, (x0, y0), a)


def main(out):
    img = Image.new("RGB", (W, H), PAPER)

    # layer 1: dark stage, lit from top-left, with a soft spotlight behind the lifted folder
    yy, xx = np.mgrid[0:DARK_END, 0:W]
    base = 38 - 20 * ((xx / W) * 0.45 + (yy / DARK_END) * 0.55)
    spot = 22 * np.exp(-(((xx - 1275) / 1050) ** 2 + ((yy - 880) / 720) ** 2))
    v = base + spot
    stage = np.stack([v, v, v + 2], -1)
    stage += np.random.default_rng(7).normal(0, 1.2, stage.shape)  # grain against banding
    img.paste(Image.fromarray(np.clip(stage, 0, 255).astype(np.uint8)), (0, 0))

    # layer 2: dock row of the app-icon folders (edge folders same size as their neighbours, cut by the page edge and dimmer), shadows fall down-right
    folder(img, -65, 1381, 480, 0.45, (22, 46), 46, 0.6)
    folder(img, 2615, 1381, 480, 0.38, (22, 46), 46, 0.6)
    folder(img, 530, 1381, 480, 0.92, (22, 46), 46, 0.6)
    folder(img, 2020, 1381, 480, 0.82, (22, 46), 46, 0.6)
    # layer 3: lifted centre folder, longer and softer shadow = higher off the plate
    folder(img, 1275, 1282, 780, 1.0, (40, 96), 90, 0.7, glow=0.08)

    # auto-hide pill resting near the screen edge
    tile(img, (824, 1639, 1727, 1762), 61, (214, 214, 214), (182, 182, 184), (10, 22), 22, 0.6, rim_a=0.9)
    gloss = rr_mask(img.size, (870, 1650, 1681, 1690), 20, 6)
    paste_color(img, gloss, (255, 255, 255), 0.35)

    # wordmark and version badge outline (the badge text stays editable in Word)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 92)
    d.text((226, 196), "DockXI", font=font, fill=(255, 255, 255))
    d.rounded_rectangle((1924, 191, 2326, 313), 61, outline=(235, 235, 235), width=4)

    # screen edge: thin rim of light, then the stage casts a soft shadow onto the paper
    d.line((0, DARK_END - 2, W, DARK_END - 2), fill=(52, 52, 56), width=2)
    sh = (0.12 * (1 - np.linspace(0, 1, 46)) ** 2)[:, None, None]
    paper = np.array(PAPER)[None, None, :] * (1 - sh)
    img.paste(Image.fromarray(np.repeat(paper, W, 1).astype(np.uint8)), (0, DARK_END))

    # hairline above the info row
    d.rectangle((225, 2988, 2325, 2990), fill=(214, 214, 212))
    img.save(out, optimize=True)


if __name__ == "__main__":
    main(sys.argv[1])
