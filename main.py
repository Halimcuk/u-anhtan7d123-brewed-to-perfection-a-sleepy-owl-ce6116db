#!/usr/bin/env python3
"""DAY 1, 6:02 AM: One Eye Open, One Crooked Heart.

A tiny sleepy owl barista on its first morning shift pours steamed milk
into an oversized red mug. One eye is half-shut, the other stares in
fierce concentration, its tongue pokes out with effort -- and the latte
heart still comes out hilariously crooked: one huge lobe, one tiny lobe,
and a tip bent sideways like it is melting. Drawn with PIL at 3x and
downsampled to a 1024x1024 PNG.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 3  # supersample factor
W = 1024

INK = (74, 44, 28)          # dark brown outline
CREAM = (255, 241, 214)
WALL_TOP = (255, 226, 178)
WALL_BOT = (250, 199, 148)
WOOD = (146, 90, 52)
WOOD_D = (110, 64, 36)
OWL = (166, 110, 66)
OWL_D = (128, 80, 44)
OWL_L = (214, 164, 108)
FACE = (255, 236, 199)
TEAL = (38, 138, 140)
TEAL_D = (26, 104, 108)
RED = (205, 62, 52)
RED_D = (164, 42, 38)
COFFEE = (92, 52, 30)
FOAM = (255, 250, 238)
STEEL = (196, 205, 212)
STEEL_D = (140, 152, 162)
PINK = (244, 150, 140)
ORANGE = (240, 140, 44)


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in names:
        try:
            return ImageFont.truetype(path, int(size * S))
        except OSError:
            continue
    return ImageFont.load_default()


class Canvas:
    """Draw in 1024-space on a supersampled image."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), CREAM)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def _box(self, box):
        return [v * S for v in box]

    def _pts(self, pts):
        return [(x * S, y * S) for x, y in pts]

    def ellipse(self, box, fill, outline=INK, width=6):
        self.d.ellipse(self._box(box), fill=fill,
                       outline=outline, width=int(width * S) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=6):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def poly(self, pts, fill, outline=INK, width=6):
        self.d.polygon(self._pts(pts), fill=fill)
        if outline:
            self.d.line(self._pts(pts + [pts[0]]), fill=outline,
                        width=int(width * S), joint="curve")

    def line(self, pts, fill=INK, width=6):
        self.d.line(self._pts(pts), fill=fill, width=int(width * S),
                    joint="curve")

    def rrect(self, box, radius, fill, outline=INK, width=6):
        self.d.rounded_rectangle(self._box(box), radius=radius * S,
                                 fill=fill, outline=outline,
                                 width=int(width * S) if outline else 1)

    def arc(self, box, start, end, fill=INK, width=6):
        self.d.arc(self._box(box), start, end, fill=fill,
                   width=int(width * S))

    def text(self, xy, s, size, fill=INK, anchor="mm", bold=True):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold),
                    fill=fill, anchor=anchor)

    def thick_curve(self, pts, fill, width):
        """Smooth thick stroke through points (Catmull-Rom-ish sampling)."""
        smooth = []
        ext = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(len(ext) - 3):
            p0, p1, p2, p3 = ext[i:i + 4]
            for t in [j / 14 for j in range(14)]:
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                           (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t +
                           (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                           (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t +
                           (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)
                smooth.append((x, y))
        smooth.append(pts[-1])
        self.line(smooth, fill=fill, width=width)
        for x, y in (smooth[0], smooth[-1]):
            self.circle(x, y, width / 2, fill, outline=None)


def gradient(c):
    small = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        small.putpixel((0, y), tuple(
            int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
            for i in range(3)))
    c.img.paste(small.resize((W * S, W * S)), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def background(c):
    gradient(c)
    # Sunrise window, top right
    c.rrect([672, 44, 972, 344], 90, (255, 214, 150), width=9)
    c.circle(822, 256, 66, (255, 176, 84), outline=None)
    c.circle(822, 256, 46, (255, 205, 110), outline=None)
    c.poly([(700, 324), (776, 256), (848, 324)], (232, 140, 92), outline=None)
    c.poly([(812, 324), (888, 248), (946, 324)], (206, 112, 78), outline=None)
    c.line([(822, 52), (822, 336)], fill=INK, width=7)
    c.line([(680, 196), (964, 196)], fill=INK, width=7)
    c.rrect([672, 44, 972, 344], 90, None, width=9)
    # Chalkboard, top left
    c.rrect([28, 26, 298, 166], 16, (52, 66, 60), width=10)
    c.text((152, 76), "DAY 1", 58, fill=(255, 244, 214))
    c.text((152, 132), "first latte", 33, fill=(255, 214, 150))
    # Wall clock showing 6:02
    c.circle(596, 104, 60, (255, 250, 238), width=9)
    for k in range(12):
        a = math.radians(k * 30)
        r1 = 48 if k % 3 == 0 else 52
        c.line([(596 + r1 * math.sin(a), 104 - r1 * math.cos(a)),
                (596 + 53 * math.sin(a), 104 - 53 * math.cos(a))], width=5)
    ha = math.radians(181)   # hour hand just past 6
    ma = math.radians(12)    # minute hand on 2 minutes
    c.line([(596, 104), (596 + 32 * math.sin(ha), 104 - 32 * math.cos(ha))],
           width=9)
    c.line([(596, 104), (596 + 46 * math.sin(ma), 104 - 46 * math.cos(ma))],
           fill=RED, width=7)
    c.circle(596, 104, 7, INK, outline=None)
    # Hanging lamps
    for x in (408,):
        c.line([(x, 0), (x, 62)], width=6)
        c.poly([(x - 44, 108), (x + 44, 108), (x + 20, 60), (x - 20, 60)],
               TEAL_D)
        c.circle(x, 116, 15, (255, 220, 130), outline=None)


def counter(c):
    c.poly([(0, 806), (1024, 806), (1024, 1024), (0, 1024)], WOOD, outline=None)
    c.rrect([-10, 786, 1034, 830], 14, WOOD_D, width=7)
    for x in range(70, 1024, 150):
        c.line([(x, 846), (x - 26, 1024)], fill=(122, 74, 42), width=6)
    # Croissant plate, bottom left
    c.ellipse([52, 884, 300, 944], (255, 250, 238), width=6)
    for i, (cx, cy, r) in enumerate([(118, 884, 34), (168, 872, 42),
                                     (220, 884, 34)]):
        c.circle(cx, cy, r, (226, 158, 80) if i != 1 else (238, 176, 96),
                 width=6)
    c.arc([132, 842, 208, 906], 200, 340, fill=(176, 108, 48), width=6)
    c.arc([96, 856, 156, 910], 210, 330, fill=(176, 108, 48), width=5)
    c.arc([196, 856, 252, 910], 210, 330, fill=(176, 108, 48), width=5)
    # Scattered coffee beans
    for cx, cy, a in [(392, 922, 20), (448, 956, -30), (352, 972, 55),
                      (520, 918, 10)]:
        c.ellipse([cx - 20, cy - 13, cx + 20, cy + 13], (96, 56, 32),
                   width=4)
        c.line([(cx - 14, cy + 6), (cx + 14, cy - 6)], fill=(60, 34, 20),
               width=4)


def owl(c):
    # Body behind the counter
    c.ellipse([138, 452, 548, 880], OWL, width=8)
    c.ellipse([206, 560, 480, 866], FACE, outline=None)
    # Ruffled cheek feathers
    for side in (-1, 1):
        for i in range(2):
            bx = 330 + side * 186
            by = 380 + i * 66
            c.circle(bx, by, 30, OWL_D, width=5)
    # Head
    c.circle(330, 372, 196, OWL, width=8)
    # Ear tufts, sticking up at odd angles (ruffled)
    c.poly([(212, 252), (188, 152), (230, 206), (254, 130), (278, 220)],
           OWL_D, width=7)
    c.poly([(486, 246), (548, 150), (468, 198), (470, 104), (420, 208)],
           OWL_D, width=7)
    # One stray feather curling off the top
    c.thick_curve([(330, 182), (322, 128), (356, 96), (392, 112)],
                  OWL_D, 17)
    c.thick_curve([(330, 182), (322, 128), (356, 96), (392, 112)],
                  OWL_L, 8)
    # Face discs
    c.ellipse([168, 262, 348, 500], FACE, outline=None)
    c.ellipse([312, 262, 492, 500], FACE, outline=None)
    # Brow feathers: one drooping, one raised in concentration
    c.thick_curve([(196, 296), (258, 322), (322, 310)], OWL_D, 20)
    c.thick_curve([(356, 282), (420, 262), (478, 286)], OWL_D, 20)

    # LEFT eye: half-shut, heavy lid, lashes
    c.ellipse([196, 306, 322, 432], (255, 255, 255), width=7)
    c.circle(262, 392, 34, (58, 36, 24), outline=None)
    c.circle(250, 380, 11, (255, 255, 255), outline=None)
    lid = []
    for i in range(21):  # top arc of the eye ellipse
        a = math.pi + math.pi * i / 20
        lid.append((259 + 63 * math.cos(a), 369 + 63 * math.sin(a)))
    for i in range(20, -1, -1):  # heavy curved lower edge of the lid
        x = 196 + 126 * i / 20
        lid.append((x, 376 + 30 * math.sin(math.pi * i / 20)))
    c.poly(lid, OWL_L, width=6)
    c.arc([216, 318, 304, 404], 18, 162, fill=OWL_D, width=6)
    for x, y, dx in [(214, 398, -14), (258, 412, -4), (304, 398, 12)]:
        c.line([(x, y), (x + dx, y + 22)], width=7)

    # RIGHT eye: wide open, pupil locked down-right on the mug
    c.ellipse([356, 300, 482, 438], (255, 255, 255), width=7)
    c.circle(438, 386, 40, (58, 36, 24), outline=None)
    c.circle(424, 370, 13, (255, 255, 255), outline=None)
    c.circle(452, 402, 6, (255, 255, 255), outline=None)

    # Beak + earnest tongue poking out sideways
    c.poly([(298, 438), (362, 438), (330, 492)], ORANGE, width=6)
    c.ellipse([338, 474, 392, 512], (244, 128, 140), width=5)
    # Blush
    c.ellipse([186, 448, 258, 486], PINK, outline=None)
    c.ellipse([414, 448, 486, 486], PINK, outline=None)

    # Apron: straps, bib, pocket with spoon, name tag
    c.line([(238, 548), (206, 452)], fill=TEAL_D, width=26)
    c.line([(424, 548), (456, 452)], fill=TEAL_D, width=26)
    c.poly([(212, 552), (452, 552), (492, 830), (172, 830)], TEAL, width=8)
    c.line([(196, 648), (468, 648)], fill=TEAL_D, width=8)
    c.rrect([238, 676, 330, 768], 12, TEAL_D, width=6)
    c.line([(338, 702), (346, 652)], fill=STEEL_D, width=10)
    c.ellipse([330, 616, 364, 658], STEEL, width=5)
    c.rrect([222, 576, 320, 628], 10, (255, 250, 238), width=6)
    c.text((271, 603), "OWL", 36, fill=TEAL_D)

    # Droopy left wing holding a striped towel
    c.poly([(168, 580), (84, 700), (110, 828), (196, 760), (206, 636)],
           OWL_D, width=7)
    c.poly([(96, 724), (168, 752), (150, 872), (84, 838)],
           (255, 250, 238), width=6)
    for i in range(3):
        y = 756 + i * 34
        c.line([(92, y), (162, y + 24)], fill=RED, width=11)


def pitcher_and_arm(c):
    # Wing arm reaching out to the pitcher
    c.thick_curve([(452, 606), (540, 560), (596, 512)], OWL_D, 74)
    c.thick_curve([(452, 606), (540, 560), (596, 512)], OWL, 56)
    # Steel milk pitcher, tilted hard toward the mug
    c.poly([(548, 420), (676, 372), (706, 512), (586, 560)], STEEL, width=8)
    c.poly([(548, 420), (676, 372), (688, 442), (566, 492)],
           (222, 230, 236), outline=None)
    # Spout lip pointing at the mug
    c.poly([(676, 372), (742, 404), (700, 452)], STEEL, width=7)
    # Milk surface inside the lip
    c.ellipse([606, 372, 716, 424], FOAM, width=6)
    # Handle
    c.arc([500, 408, 612, 536], 96, 282, fill=STEEL_D, width=20)
    c.arc([500, 408, 612, 536], 96, 282, fill=INK, width=5)
    # Feather fingers gripping the handle
    for i, (x, y) in enumerate([(566, 470), (556, 506), (560, 540)]):
        c.ellipse([x - 34, y - 19, x + 34, y + 19], OWL_D, width=5)
    # The milk stream: one thick white ribbon, wobbling
    c.thick_curve([(724, 416), (712, 478), (706, 536), (700, 596)],
                  (255, 255, 255), 30)
    c.thick_curve([(724, 416), (712, 478), (706, 536), (700, 596)],
                  (255, 244, 220), 16)
    # Splash droplets where it lands
    for x, y, r in [(664, 580, 10), (742, 576, 11), (704, 556, 8)]:
        c.circle(x, y, r, FOAM, outline=None)


def crooked_heart(c, cx, cy):
    """Latte heart: huge left lobe, tiny right lobe, bent melting tip."""
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
             - math.cos(4 * t))
        # Lopsided: stretch the left lobe, squash the right one
        x = x * 1.42 if x < 0 else x * 0.66
        depth = max(0.0, -y) / 17.0          # 0 at top, ~1 at the tip
        x += 10.0 * depth * depth             # tip bends sideways
        ang = math.radians(-11)               # whole heart lists over
        rx = x * math.cos(ang) - y * math.sin(ang)
        ry = x * math.sin(ang) + y * math.cos(ang)
        pts.append((cx + rx * 5.7, cy - ry * 3.95))  # squashed by mug angle
    # Soft shadow, then foam
    c.poly([(x + 7, y + 8) for x, y in pts], (70, 38, 22), outline=None)
    c.poly(pts, FOAM, outline=(232, 206, 168), width=5)
    # A runaway foam blob escaping the heart
    c.circle(cx + 116, cy + 30, 14, FOAM, outline=(232, 206, 168), width=4)
    c.circle(cx + 140, cy + 44, 9, FOAM, outline=(232, 206, 168), width=4)


def mug(c):
    # Saucer
    c.ellipse([516, 862, 972, 936], (255, 250, 238), width=7)
    c.ellipse([580, 878, 908, 922], (238, 222, 196), outline=None)
    # Handle
    c.arc([828, 640, 988, 824], -72, 78, fill=RED_D, width=42)
    c.arc([828, 640, 988, 824], -72, 78, fill=INK, width=6)
    # Mug body
    c.poly([(552, 612), (928, 612), (896, 884), (584, 884)], RED, width=8)
    c.poly([(552, 612), (640, 612), (624, 884), (584, 884)],
           (226, 96, 84), outline=None)
    c.poly([(552, 612), (928, 612), (896, 884), (584, 884)], None, width=8)
    # A white stripe and a tiny painted heart, straight -- for contrast
    c.poly([(566, 742), (914, 742), (906, 792), (574, 792)],
           (255, 244, 220), outline=None)
    # Coffee surface
    c.ellipse([552, 536, 928, 688], (255, 250, 238), width=8)
    c.ellipse([576, 550, 904, 674], COFFEE, outline=None)
    c.ellipse([576, 550, 904, 674], None, outline=(70, 38, 22), width=5)
    crooked_heart(c, 742, 604)
    # Steam curls
    for x, sway in ((866, 24),):
        c.thick_curve([(x, 512), (x + sway, 462), (x - sway, 414),
                       (x + sway // 2, 368)], (255, 255, 255), 15)


def zzz(c):
    for x, y, size, col in [(542, 292, 40, TEAL_D), (580, 240, 54, TEAL),
                            (626, 182, 70, TEAL_D)]:
        c.text((x, y), "Z", size, fill=col)
    # One bead of concentration sweat
    c.poly([(516, 300), (496, 348), (536, 348)], (140, 205, 235), width=5)
    c.circle(516, 346, 20, (140, 205, 235), width=5)


def main():
    c = Canvas()
    background(c)
    owl(c)
    counter(c)
    mug(c)
    pitcher_and_arm(c)
    zzz(c)
    img = c.img.resize((W, W), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") and os.access("/output", os.W_OK)
        else os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
