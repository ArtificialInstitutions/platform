"""Drawing kit for the emblem: plates with rounded corners, ring segments, and lettering set on a circle as outlines."""
import math
import os

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
SAIRA = os.path.join(HERE, 'fonts', 'saira-latin-600-normal.woff2')

# The nine colleges of the election of the doge of Venice, in order.
COLLEGES = [30, 9, 40, 12, 25, 9, 45, 11, 41]


def f(v):
    """A number as short text."""
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def rpoly(p, r=8):
    """Path of a closed polygon with rounded corners."""
    n = len(p)
    d = ''
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]

        def toward(q, dist):
            length = math.hypot(q[0] - b[0], q[1] - b[1])
            t = min(dist, length * 0.5) / length
            return (b[0] + (q[0] - b[0]) * t, b[1] + (q[1] - b[1]) * t)

        if r <= 0.01:
            d += ('M' if i == 0 else 'L') + f'{f(b[0])} {f(b[1])}'
            continue
        v1 = (a[0] - b[0], a[1] - b[1])
        v2 = (c[0] - b[0], c[1] - b[1])
        cos = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
        ang = math.acos(max(-1, min(1, cos)))
        dist = r / math.tan(ang / 2) if ang > 0.01 else 0
        p1, p2 = toward(a, dist), toward(c, dist)
        d += ('M' if i == 0 else 'L') + f'{f(p1[0])} {f(p1[1])}Q{f(b[0])} {f(b[1])} {f(p2[0])} {f(p2[1])}'
    return d + 'Z'


def pol(cx, cy, r, deg):
    """Point at radius r; the angle is in degrees, clockwise from the top."""
    t = math.radians(deg)
    return (cx + r * math.sin(t), cy - r * math.cos(t))


def arc_band(cx, cy, r0, r1, a0, a1):
    """Path of a piece of a ring between radii r0 < r1, from angle a0 to a1."""
    p0, p1 = pol(cx, cy, r1, a0), pol(cx, cy, r1, a1)
    q1, q0 = pol(cx, cy, r0, a1), pol(cx, cy, r0, a0)
    big = 1 if (a1 - a0) % 360 > 180 else 0
    return (f'M{f(p0[0])} {f(p0[1])}A{f(r1)} {f(r1)} 0 {big} 1 {f(p1[0])} {f(p1[1])}L{f(q1[0])} {f(q1[1])}'
            f'A{f(r0)} {f(r0)} 0 {big} 0 {f(q0[0])} {f(q0[1])}Z')


def college_ring(cx, cy, r0, r1, fill, gap=3.0):
    """Nine arcs, each as long as one college of the doge's election."""
    k = (360 - gap * len(COLLEGES)) / sum(COLLEGES)
    a = gap / 2
    out = ''
    for n in COLLEGES:
        out += f'<path d="{arc_band(cx, cy, r0, r1, a, a + n * k)}" fill="{fill}"/>'
        a += n * k + gap
    return out


_font = None


def _saira():
    global _font
    if _font is None:
        t = TTFont(SAIRA)
        _font = (t.getGlyphSet(), t.getBestCmap(), t['head'].unitsPerEm)
    return _font


def text_width(text, size, track=0):
    gs, cmap, upm = _saira()
    return sum(gs[cmap[ord(ch)]].width * size / upm for ch in text) + track * (len(text) - 1)


def text_circle(text, size, cx, cy, r, track=0, bottom=False):
    """Lettering as outlines on a circle, centred on the top; with bottom=True centred on the bottom, tops toward the centre."""
    gs, cmap, upm = _saira()
    s = size / upm
    advs = [gs[cmap[ord(ch)]].width * s for ch in text]
    pen = SVGPathPen(gs)
    pos = -(sum(advs) + track * (len(text) - 1)) / 2
    for ch, adv in zip(text, advs):
        ang = (pos + adv / 2) / r
        if ch != ' ':
            if bottom:
                tr = Transform().translate(cx, cy).rotate(-ang).translate(-adv / 2, r).scale(s, -s)
            else:
                tr = Transform().translate(cx, cy).rotate(ang).translate(-adv / 2, -r).scale(s, -s)
            gs[cmap[ord(ch)]].draw(TransformPen(pen, tr))
        pos += adv + track
    return pen.getCommands()


def text_line(text, size, x, y, track=0):
    """Lettering as outlines on a straight line, starting at x."""
    gs, cmap, upm = _saira()
    s = size / upm
    pen = SVGPathPen(gs)
    pos = x
    for ch in text:
        adv = gs[cmap[ord(ch)]].width * s
        if ch != ' ':
            gs[cmap[ord(ch)]].draw(TransformPen(pen, Transform().translate(pos, y).scale(s, -s)))
        pos += adv + track
    return pen.getCommands()
