#!/usr/bin/env python3
"""Make the QR code PNGs for a URL.   python3 make_qr.py <URL>
Writes ./qr/qr-code.png (plain, 3000x3000) and ./qr/qr-notice-board.png (A4 print sheet, 300 dpi).
Then decodes both to confirm they contain the URL. Needs: opencv (cv2), numpy, Pillow."""
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

url = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qr")
os.makedirs(out, exist_ok=True)

p = cv2.QRCodeEncoder_Params()
p.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_H   # ~30% damage tolerance
enc = cv2.QRCodeEncoder_create(p)
m = enc.encode(url)                                       # 1 = light, 0 = dark; includes its own small border
m = (m > 127).astype(np.uint8)
# crop to the module grid: find dark bounding box, then add a 4-module quiet zone
ys, xs = np.where(m == 0)
m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
# the encoder renders each module as k pixels; detect k from the first run of dark pixels
row = m[0]; k = 1
run = 0
for v in row:
    if v == 0: run += 1
    else: break
k = max(1, run // 7)             # finder pattern is 7 modules wide
mods = m[::k, ::k]
n = mods.shape[0]
quiet = 4
grid = np.ones((n + 2 * quiet, n + 2 * quiet), np.uint8) * 255
grid[quiet:quiet + n, quiet:quiet + n] = np.where(mods == 0, 0, 255)
scale = max(1, 3000 // grid.shape[0])
big = np.kron(grid, np.ones((scale, scale), np.uint8))
img = Image.fromarray(big).convert("L")
img = img.resize((3000, 3000), Image.NEAREST)
img.save(os.path.join(out, "qr-code.png"), dpi=(300, 300))

# A4 notice-board sheet at 300 dpi: white logo strip, #0092C9 title band, QR, instructions
W, H = 2480, 3508
brand = (0, 146, 201)        # #0092C9
brand_dark = (0, 88, 122)    # #00587A
sheet = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(sheet)
def font(size, bold=False):
    f = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else "/usr/share/fonts/truetype/freefont/FreeSans.ttf"
    return ImageFont.truetype(f, size) if os.path.exists(f) else ImageFont.load_default()
def center(text, y, f, fill):
    w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill)
logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png")).convert("RGB")
lh = 300; lw = int(logo.width * lh / logo.height)
sheet.paste(logo.resize((lw, lh), Image.LANCZOS), ((W - lw) // 2, 110))
d.rectangle([0, 470, W, 960], fill=brand)
center("EMPLOYEE ATTENDANCE", 560, font(130, True), "white")
center("& OVERTIME POLICY", 715, font(130, True), "white")
q = img.resize((1700, 1700), Image.NEAREST).convert("RGB")
sheet.paste(q, ((W - 1700) // 2, 1100))
center("SCAN TO READ THE POLICY", 2900, font(110, True), brand_dark)
center("Choose your language to read the policy", 3055, font(66), (77, 99, 112))
center("English  -  Arabic  -  Hindi  -  Bengali  -  Nepali  -  Tamil  -  Sinhala  -  Urdu", 3160, font(58), (77, 99, 112))
center("Ref. CL/HR/MEMO-031", 3350, font(50), (120, 140, 150))
sheet.save(os.path.join(out, "qr-notice-board.png"), dpi=(300, 300))

det = cv2.QRCodeDetector()
for name in ("qr-code.png", "qr-notice-board.png"):
    im = cv2.imread(os.path.join(out, name))
    val, pts, _ = det.detectAndDecode(im)
    print(name, im.shape[:2], "decodes to:", val, "| matches:", val == url)
