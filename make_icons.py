import math
from PIL import Image, ImageDraw, ImageFilter

S = 2048  # supersample canvas
BG = (255, 248, 236, 255)      # #fff8ec
SUN = (255, 183, 3, 255)       # #ffb703
SUN_DEEP = (232, 137, 12, 255) # #e8890c
INK = (38, 34, 27, 255)        # #26221b
CORAL = (239, 108, 61, 255)    # #ef6c3d
WHITE = (255, 255, 255, 255)
PENCIL_BODY = (255, 209, 102, 255)

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# --- background: warm cream rounded square (iOS rounds it anyway; slight radius keeps it tidy)
r = int(S * 0.22)
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=BG)

# --- soft warm glow behind the star
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([S * 0.10, S * 0.06, S * 0.90, S * 0.86], fill=(255, 209, 102, 120))
glow = glow.filter(ImageFilter.GaussianBlur(S * 0.06))
img.alpha_composite(glow)
d = ImageDraw.Draw(img)

cx, cy = S * 0.5, S * 0.455
R = S * 0.335     # outer radius
r_in = R * 0.46   # inner radius


def star(cx, cy, R, r_in, points=5, rot=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        ang = rot + i * math.pi / points
        rad = R if i % 2 == 0 else r_in
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


outer = star(cx, cy, R, r_in)
# drop shadow under the star
sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sd = ImageDraw.Draw(sh)
sd.polygon([(x + S * 0.012, y + S * 0.022) for x, y in outer], fill=(180, 110, 20, 90))
sh = sh.filter(ImageFilter.GaussianBlur(S * 0.018))
img.alpha_composite(sh)

d = ImageDraw.Draw(img)
d.polygon(outer, fill=SUN, outline=SUN_DEEP)
# thick warm outline
d.line(outer + [outer[0]], fill=SUN_DEEP, width=int(S * 0.022), joint="curve")


# --- star face: friendly eyes + smile (reads well at 180px)
eye_y = cy + R * 0.02
for ex in (cx - R * 0.26, cx + R * 0.26):
    d.ellipse([ex - R * 0.062, eye_y - R * 0.10, ex + R * 0.062, eye_y + R * 0.10], fill=INK)
# smile
sw = int(S * 0.030)
d.arc([cx - R * 0.30, eye_y - R * 0.02, cx + R * 0.30, eye_y + R * 0.40],
      start=20, end=160, fill=INK, width=sw)

# cheek blush, clipped inside the star so it never smudges past the edge
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).polygon(outer, fill=255)
cheek = Image.new("RGBA", (S, S), (0, 0, 0, 0))
cd = ImageDraw.Draw(cheek)
for ex in (cx - R * 0.46, cx + R * 0.46):
    cd.ellipse([ex - R * 0.14, eye_y + R * 0.12, ex + R * 0.14, eye_y + R * 0.30], fill=(255, 122, 74, 130))
cheek = cheek.filter(ImageFilter.GaussianBlur(S * 0.012))
img.alpha_composite(Image.composite(cheek, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))
d = ImageDraw.Draw(img)

# --- pencil: diagonal, tucked under the star at bottom-right
pcx, pcy = S * 0.685, S * 0.775
pw, pl = S * 0.105, S * 0.46
ang = math.radians(-38)


def rot_pt(x, y):
    return (pcx + x * math.cos(ang) - y * math.sin(ang),
            pcy + x * math.sin(ang) + y * math.cos(ang))


body = [rot_pt(-pl / 2, -pw / 2), rot_pt(pl / 2 - pw * 0.9, -pw / 2),
        rot_pt(pl / 2 - pw * 0.9, pw / 2), rot_pt(-pl / 2, pw / 2)]
d.polygon(body, fill=PENCIL_BODY, outline=SUN_DEEP)
d.line(body + [body[0]], fill=SUN_DEEP, width=int(S * 0.010), joint="curve")

# wood tip
tip = [rot_pt(pl / 2 - pw * 0.9, -pw / 2), rot_pt(pl / 2, 0), rot_pt(pl / 2 - pw * 0.9, pw / 2)]
d.polygon(tip, fill=(255, 236, 200, 255), outline=SUN_DEEP)
# graphite point
g_tip = [rot_pt(pl / 2 - pw * 0.22, -pw * 0.16), rot_pt(pl / 2, 0), rot_pt(pl / 2 - pw * 0.22, pw * 0.16)]
d.polygon(g_tip, fill=INK)

# eraser end
er = [rot_pt(-pl / 2, -pw / 2), rot_pt(-pl / 2 + pw * 0.42, -pw / 2),
      rot_pt(-pl / 2 + pw * 0.42, pw / 2), rot_pt(-pl / 2, pw / 2)]
d.polygon(er, fill=CORAL, outline=SUN_DEEP)

# --- sparkles
def sparkle(x, y, s, color):
    d.polygon([(x, y - s), (x + s * 0.26, y - s * 0.26), (x + s, y),
               (x + s * 0.26, y + s * 0.26), (x, y + s),
               (x - s * 0.26, y + s * 0.26), (x - s, y),
               (x - s * 0.26, y - s * 0.26)], fill=color)


sparkle(S * 0.185, S * 0.235, S * 0.052, SUN_DEEP)
sparkle(S * 0.845, S * 0.335, S * 0.040, SUN_DEEP)
sparkle(S * 0.775, S * 0.175, S * 0.030, (255, 209, 102, 255))

for size in (512, 192, 180):
    img.resize((size, size), Image.LANCZOS).save(f"taeyang-study/icon-{size}.png")
print("ok")
