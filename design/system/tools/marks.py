# Candidate marks for Artificial Institutions. Each returns the inner SVG for a 300 x 300 box.
# fg = the mark's ink, bg = the ground it sits on (needed where a shape is cut out of another).
import math
C = 150; R = 130
def hexpts(r, cx=C, cy=C, rot=-90):
    return [(cx + r * math.cos(math.radians(rot + 60 * i)), cy + r * math.sin(math.radians(rot + 60 * i))) for i in range(6)]
V = hexpts(R)
P = lambda pts: ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

_n = [0]
def uid():
    _n[0] += 1; return f'k{_n[0]}'

def stencil(fg, bg=None):
    g = 0.115; segs = ''; k = uid()
    for i in range(6):
        a, b = lerp(V[i], V[(i + 1) % 6], g), lerp(V[i], V[(i + 1) % 6], 1 - g)
        segs += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>'
    # the stencil cut through the A is a real gap, so the mark sits on any ground
    return (f'<clipPath id="{k}"><rect x="0" y="0" width="300" height="163"/><rect x="0" y="171" width="300" height="129"/></clipPath>'
            f'<g fill="none" stroke="{fg}" stroke-width="24">{segs}</g>'
            f'<polyline points="95,208 130,96 165,208" fill="none" stroke="{fg}" stroke-width="27" stroke-linejoin="bevel" clip-path="url(#{k})"/>'
            f'<line x1="201" y1="92" x2="201" y2="208" stroke="{fg}" stroke-width="27"/>')

def block(fg, bg=None):
    k = uid()
    return (f'<mask id="{k}"><rect width="300" height="300" fill="#fff"/><polygon points="{P(hexpts(109))}" fill="none" stroke="#000" stroke-width="4"/>'
            f'<g fill="none" stroke="#000" stroke-width="28" stroke-linejoin="bevel"><polyline points="93,206 129,98 165,206"/><line x1="202" y1="94" x2="202" y2="206"/></g></mask>'
            f'<polygon points="{P(V)}" fill="{fg}" mask="url(#{k})"/>')

def portico(fg, bg=None):
    roof = f'<polyline points="{V[5][0]:.1f},{V[5][1]:.1f} {V[0][0]:.1f},{V[0][1]:.1f} {V[1][0]:.1f},{V[1][1]:.1f}" fill="none" stroke="{fg}" stroke-width="30" stroke-linejoin="miter" stroke-miterlimit="3"/>'
    cols = ''.join(f'<rect x="{x - 14}" y="122" width="28" height="104" fill="{fg}"/>' for x in (76, 150, 224))
    return roof + cols + f'<rect x="40" y="244" width="220" height="18" fill="{fg}"/>'

def split(fg, bg=None):
    s = 28; gap = 9; k = uid()
    left = [V[0], V[5], V[4], V[3]]
    right = [(V[0][0] + gap, V[0][1] + s), (V[1][0] + gap, V[1][1] + s), (V[2][0] + gap, V[2][1] + s), (V[3][0] + gap, V[3][1] + s)]
    return (f'<mask id="{k}"><rect x="-20" y="-20" width="340" height="340" fill="#fff"/><polyline points="64,204 97,104 130,204" fill="none" stroke="#000" stroke-width="22" stroke-linejoin="bevel"/></mask>'
            f'<g transform="translate(-4,-14)"><polygon points="{P(left)}" fill="{fg}" mask="url(#{k})"/>'
            f'<polygon points="{P(right)}" fill="none" stroke="{fg}" stroke-width="13" stroke-linejoin="miter"/>'
            f'<line x1="{C + gap + 53}" y1="{104 + s}" x2="{C + gap + 53}" y2="{204 + s}" stroke="{fg}" stroke-width="22"/></g>')

def ceremonial(fg, bg=None):
    out = f'<polygon points="{P(V)}" fill="none" stroke="{fg}" stroke-width="9"/>'
    o, i = hexpts(117), hexpts(104); ticks = ''
    for e in range(6):
        for k in range(8):                       # 48 ticks: one for each year of a match
            t = (k + 0.5) / 8
            a, b = lerp(o[e], o[(e + 1) % 6], t), lerp(i[e], i[(e + 1) % 6], t)
            ticks += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke-width="{5 if k in (0, 7) else 3}"/>'
    out += f'<g stroke="{fg}">{ticks}</g>'
    out += f'<polygon points="{P(hexpts(93))}" fill="none" stroke="{fg}" stroke-width="3"/>'
    out += f'<g fill="none" stroke="{fg}" stroke-width="21" stroke-linejoin="bevel"><polyline points="104,196 132,108 160,196"/><line x1="191" y1="105" x2="191" y2="196"/></g>'
    return out

def seal(code='ITA', serial='0047', year='2026', cls='ai-seal', label=None):
    """The seal of a governing AI. Inline SVG: colour comes from the text colour, type from the stylesheet."""
    g = 0.115; segs = ''
    for i in range(6):
        a, b = lerp(V[i], V[(i + 1) % 6], g), lerp(V[i], V[(i + 1) % 6], 1 - g)
        segs += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>'
    label = label or f'Seal of a governing AI: {code}, number {serial}, {year}'
    return (f'<svg class="{cls}" viewBox="0 0 300 300" role="img" aria-label="{label}"><g fill="none" stroke="currentColor" stroke-width="14">{segs}</g>'
            f'<polygon points="{P(hexpts(102))}" fill="none" stroke="currentColor" stroke-width="3"/>'
            f'<text class="code" x="150" y="112" text-anchor="middle" font-size="27" letter-spacing="6">{code}</text>'
            f'<text class="serial" x="150" y="176" text-anchor="middle" font-size="62">{serial}</text>'
            f'<text class="year" x="150" y="214" text-anchor="middle" font-size="25" letter-spacing="4">{year}</text></svg>')

MARKS = [('A', 'Stencil', stencil, 'The mark you have, redrawn: heavier letters, even gaps, one stencil cut through the A.'),
         ('B', 'Block', block, 'A solid seal with the letters cut out of it. The strongest at small sizes; ready as an app icon.'),
         ('C', 'Portico', portico, 'The hexagon read as a building: the roof is the A, the pillars are the I. It says "institution" at once, but sits close to the common sign for a bank.'),
         ('D', 'Split', split, 'One seal in two halves that do not line up: a solid half and an open half. The loud and the quiet volume in one sign.'),
         ('E', 'Ceremonial', ceremonial, 'A fine seal for large sizes, with 48 marks around it, one for each year of a match. It needs a simpler partner when small.')]
def svg(fn, fg, bg, size=300, extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="{size}" height="{size}"{extra}>{fn(fg, bg)}</svg>'
if __name__ == '__main__':
    # writes the fifteen candidate files beside this folder:  python3 design/system/tools/marks.py
    import os
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'marks')
    for k, name, fn, _ in MARKS:
        for tone, fg in (('ink', '#0C0B09'), ('sand', '#E6D3A8'), ('acid', '#F5E61B')):
            open(os.path.join(out, f'mark-{k}-{name.lower()}-{tone}.svg'), 'w').write(svg(fn, fg, None))
