#!/usr/bin/env python3
"""Makes the test pictures in work/ from three public-domain NASA photographs and one drawn screen.
usage: make_images.py FOLDER_WITH_JPEGS   (needs Pillow; run on the VPS, copy work/ to the desktop)

Originals: images-api.nasa.gov, ids iss073e0508025, iss071e581260_alt, iss037e026913. Each is shrunk
to half size, which removes the JPEG block pattern. The screen is this script's own neighbours' source
code drawn as an editor would show it, with smoothed text on a flat background.
"""
import glob, os, struct, sys
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); work = os.path.join(here, "work"); os.makedirs(work, exist_ok=True)
def save(name, im):
    im = im.convert("RGBA"); im.putalpha(255)
    with open(f"{work}/{name}.rgba", "wb") as f: f.write(struct.pack("<II", *im.size) + im.tobytes())
    print(name, im.size)
for name, nasa in (("window", "iss073e0508025"), ("horizon", "iss071e581260_alt"), ("cupola", "iss037e026913")):
    im = Image.open(f"{sys.argv[1]}/{nasa}.jpg"); save(name, im.resize((im.width // 2, im.height // 2), Image.LANCZOS))
im = Image.new("RGB", (3840, 2160), (30, 31, 38)); d = ImageDraw.Draw(im)
font = ImageFont.truetype(next(p for p in glob.glob("/usr/share/fonts/truetype/**/*Mono*.ttf", recursive=True) if "Bold" not in p and "Oblique" not in p), 26)
text = [l.rstrip("\n") for f in sorted(glob.glob(here + "/../*.py") + glob.glob(here + "/../place/*.c")) for l in open(f)]
colors = [(212, 212, 212), (86, 156, 214), (206, 145, 120), (106, 153, 85)]
for col in range(3):
    for row in range(62):
        i = col * 62 + row; line = text[i % len(text)][:72]
        d.text((20 + col * 1270, 30 + row * 34), f"{i + 1:4d}", (110, 110, 120), font)
        d.text((110 + col * 1270, 30 + row * 34), line, colors[3 if line.lstrip().startswith(("#", "//")) else sum(map(ord, line[:12])) % 3], font)
save("editor", im)
