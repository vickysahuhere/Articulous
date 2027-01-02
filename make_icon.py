from pathlib import Path
from PIL import Image, ImageDraw

ico_path = Path(__file__).resolve().parent / "articulous.ico"
legacy_ico = Path(__file__).resolve().parent / "blender_bridge.ico"

# Render at 4x supersampled resolution (1024x1024) for razor-sharp anti-aliasing down to 16px
S = 1024
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Gradient saffron-orange rounded squircle background
mask = Image.new("L", (S, S), 0)
mdraw = ImageDraw.Draw(mask)
pad = 36
rad = 236
mdraw.rounded_rectangle((pad, pad, S - pad, S - pad), radius=rad, fill=255)

grad = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gpx = grad.load()
top_rgb = (255, 130, 48)
bot_rgb = (220, 74, 0)
for y in range(S):
    t = max(0.0, min(1.0, (y - pad) / (S - 2 * pad)))
    r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * t)
    g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * t)
    b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * t)
    for x in range(S):
        gpx[x, y] = (r, g, b, 255)

img.paste(grad, (0, 0), mask)

# Subtle warm top rim highlight inside the squircle
rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
rdraw = ImageDraw.Draw(rim)
rdraw.rounded_rectangle(
    (pad + 6, pad + 6, S - pad - 6, S - pad - 6),
    radius=rad - 6,
    outline=(255, 255, 255, 95),
    width=10,
)
img = Image.alpha_composite(img, rim)

# Soft radial highlight behind bunny head
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gl = ImageDraw.Draw(glow)
gl.ellipse((190, 170, 834, 830), fill=(255, 210, 168, 42))
img = Image.alpha_composite(img, glow)


def draw_rotated_ellipse(base: Image.Image, cx: float, cy: float, rx: float, ry: float, angle_deg: float, fill):
    tmp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)
    rot = tmp.rotate(angle_deg, resample=Image.BICUBIC, center=(cx, cy))
    return Image.alpha_composite(base, rot)


white = (255, 255, 255, 255)
inner_ear = (255, 190, 145, 255)
cheek = (255, 200, 162, 200)
ink = (22, 20, 18, 255)
orange_nose = (255, 92, 0, 255)
scarf_deep = (196, 62, 0, 255)
scarf_hi = (255, 150, 76, 210)

# Bunny ears (angled slightly outward, thick & bold for 16px readability)
img = draw_rotated_ellipse(img, 368, 305, 98, 212, 11, white)
img = draw_rotated_ellipse(img, 372, 320, 48, 128, 11, inner_ear)
img = draw_rotated_ellipse(img, 656, 305, 98, 212, -11, white)
img = draw_rotated_ellipse(img, 652, 320, 48, 128, -11, inner_ear)

# Plump white head
draw = ImageDraw.Draw(img)
draw.ellipse((220, 405, 804, 875), fill=white)

# Soft rosy cheeks
cheek_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
cd = ImageDraw.Draw(cheek_layer)
cd.ellipse((268, 655, 384, 728), fill=cheek)
cd.ellipse((640, 655, 756, 728), fill=cheek)
img = Image.alpha_composite(img, cheek_layer)

draw = ImageDraw.Draw(img)

# Crisp obsidian eyes + specular glint
for ex in (408, 616):
    draw.ellipse((ex - 42, 608 - 42, ex + 42, 608 + 42), fill=ink)
    draw.ellipse((ex - 26, 592 - 14, ex - 2, 592 + 14), fill=white)

# Cute saffron nose
draw.ellipse((512 - 38, 678 - 27, 512 + 38, 678 + 27), fill=orange_nose)

# Gentle smile (simple curved arc)
draw.arc((458, 688, 566, 772), start=18, end=162, fill=ink, width=22)

# Signature orange scarf collar band at base
draw.rounded_rectangle((318, 822, 706, 908), radius=43, fill=scarf_deep)
scarf_gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sd = ImageDraw.Draw(scarf_gl)
sd.rounded_rectangle((352, 838, 672, 868), radius=15, fill=scarf_hi)
img = Image.alpha_composite(img, scarf_gl)

# Downsample to crisp ICO sizes
icon_256 = img.resize((256, 256), Image.LANCZOS)
for target in (ico_path, legacy_ico):
    icon_256.save(target, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

# Also emit preview PNGs in the current directory if requested via env? No, keep workspace clean!
print("Saved bunny icons:", ico_path, legacy_ico)
