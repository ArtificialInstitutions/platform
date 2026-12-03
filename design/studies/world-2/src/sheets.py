# Packs each overlay film (38 frames with nothing under them) into one picture of 8 by 5 frames, for the globe page.
# Run: python3 sheets.py <folder with ovr_<name>/000.png ...> <out folder>
import sys, os, glob
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for d in sorted(glob.glob(os.path.join(src, 'ovr_*'))):
    fr = sorted(glob.glob(d + '/*.png'))
    if len(fr) < 38: continue
    sh = Image.new('RGBA', (8 * 480, 5 * 270), (0, 0, 0, 0))
    for i, f in enumerate(fr[:38]): sh.paste(Image.open(f).convert('RGBA').resize((480, 270), Image.LANCZOS), ((i % 8) * 480, (i // 8) * 270))
    name = os.path.basename(d)[4:]
    sh.save(os.path.join(out, name + '.webp'), quality=72, method=4)
    print(name, os.path.getsize(os.path.join(out, name + '.webp')) // 1024, 'KB')
