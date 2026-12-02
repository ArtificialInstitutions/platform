# One film that joins the globe stills to the event films: orbit, region, country with the decision seal,
# then war (three stills) and poverty, protest and prosperity (a close film in a plate over the country still).
# Flat compositing with PIL; nothing is rendered again. Run: python3 reel.py   -> reel/globe-to-events.mp4
import os, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

W, H = 1280, 720
ST = '/home/claude/world/stills/'; FI = '/home/claude/pov/film/'; OUT = '/home/claude/reel/frames/'
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(OUT + '*.jpg'): os.remove(f)
if not os.path.exists('/home/claude/reel/plex-400.ttf'):
    f = TTFont('/home/claude/ds/work/fontsource-ibm-plex-sans-5.3.0/package/files/ibm-plex-sans-latin-400-normal.woff'); f.flavor = None; f.save('/home/claude/reel/plex-400.ttf')
F = lambda n, s: ImageFont.truetype(f'/home/claude/reel/{n}.ttf', s)
SLATE, TEXT, QUIET = (15, 26, 34), (230, 235, 237), (201, 209, 214)
COL = dict(war='#FF6B81', poverty='#FF6B81', protest='#F08A45', prosperity='#B4F0E2')
n = [0]


def still(name, zoom=1.0, cx=.5, cy=.5):
    im = Image.open(ST + name + '.jpg').convert('RGB')
    w, h = W / zoom, H / zoom
    x0, y0 = (W - w) * cx, (H - h) * cy
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def plate(d, box, cut=0):
    x0, y0, x1, y1 = box
    if cut: d.polygon([(x0 + cut, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + cut)], fill=SLATE)
    else: d.rounded_rectangle(box, 3, fill=SLATE)


def year(d, y):
    plate(d, (28, 26, 28 + 36 + int(F('saira-800', 40).getlength(str(y))), 26 + 62))
    d.text((46, 30), str(y), font=F('saira-800', 40), fill=TEXT)


def caption(d, kind, title, line):
    w = max(F('saira-600', 36).getlength(title), F('plex-400', 22).getlength(line)) + 56
    y0 = H - 28 - 104
    plate(d, (28, y0, 28 + w, H - 28))
    d.rectangle((28, y0, 32, H - 28), fill=COL[kind])
    d.text((50, y0 + 8), title, font=F('saira-600', 36), fill=TEXT)
    d.text((50, y0 + 60), line, font=F('plex-400', 22), fill=QUIET)


def emit(im):
    im.save(OUT + f'{n[0]:04d}.jpg', quality=92); n[0] += 1


def fade(a, b, k=8):
    for i in range(1, k + 1): emit(Image.blend(a, b, i / (k + 1)))


def hold(name, frames, z0, z1, deco=None, cx=.5, cy=.5):
    last = None
    for i in range(frames):
        im = still(name, z0 + (z1 - z0) * i / max(1, frames - 1), cx, cy)
        if deco: deco(ImageDraw.Draw(im))
        emit(im); last = im
    return last


def first(name, z, deco=None, cx=.5, cy=.5):
    im = still(name, z, cx, cy)
    if deco: deco(ImageDraw.Draw(im))
    return im


# ---- from orbit down to a country and its decision
a = hold('orbit', 30, 1.0, 1.10)
fade(a, first('region', 1.0)); a = hold('region', 30, 1.0, 1.08, cx=.55, cy=.5)
fade(a, first('italy_seal', 1.0)); a = hold('italy_seal', 36, 1.0, 1.05)

# ---- war: seen from the country height, no plate needed
W_ = [('war_before', 2046, 'Columns gather at the border.'), ('war_during', 2047, 'They cross. Towns burn.'), ('war_after', 2049, 'The front has moved south.')]
for name, y, line in W_:
    deco = lambda d, y=y, line=line: (year(d, y), caption(d, 'war', 'War', line))
    fade(a, first(name, 1.0, deco)); a = hold(name, 24, 1.0, 1.04, deco)

# ---- the other three: the country still, then the close film in a plate anchored on the place
EV = [('poverty', 'poverty_before', 'pov_lights', 2055, 'Poverty', 'Income is a fifth below its peak. The lights go out.', (430, 330)),
      ('protest', 'protest_before', 'pro_march', 2042, 'Protest', 'A march fills the avenue.', (600, 380)),
      ('prosperity', 'prosperity_before', 'rise_sky', 2041, 'Prosperity', 'Income is twice its 2025 level. A skyline goes up.', (520, 360))]
PW, PH = 704, 396
for kind, back, film, y, title, line, spot in EV:
    frames = sorted(glob.glob(FI + film + '/*.png'))
    base_deco = lambda d, y=y: year(d, y)
    fade(a, first(back, 1.0, base_deco)); a = hold(back, 12, 1.0, 1.02, base_deco)
    px, py = W - 28 - PW, 110
    for i, fp in enumerate(frames + [frames[-1]] * 8):
        im = still(back, 1.02); d = ImageDraw.Draw(im)
        year(d, y)
        grow = min(1.0, (i + 1) / 5)
        d.line([spot, (px + 20, py + 20)], fill=TEXT, width=2)
        d.ellipse((spot[0] - 9, spot[1] - 9, spot[0] + 9, spot[1] + 9), outline=TEXT, width=3)
        w, h = int((PW + 12) * grow), int((PH + 12) * grow)
        plate(d, (px - 6, py - 6, px - 6 + w, py - 6 + h), cut=22)
        if grow >= 1:
            fr = Image.open(fp).convert('RGB').resize((PW, PH), Image.LANCZOS)
            mask = Image.new('L', (PW, PH), 255); ImageDraw.Draw(mask).polygon([(0, 0), (20, 0), (0, 20)], fill=0)
            im.paste(fr, (px, py), mask)
            caption(d, kind, title, line)
        emit(im); a = im

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', OUT + '%04d.jpg', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '20', '/home/claude/reel/globe-to-events.mp4'], check=True)
print('frames', n[0], 'seconds', n[0] / 12)
