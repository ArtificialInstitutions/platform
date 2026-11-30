"""Writes every emblem file in ../svg. Run: python3 design/emblem/src/build.py (needs fonttools and brotli).

Each file is drawn through a mask, so nothing in it depends on the colour behind it.
"""
import os

import janus
from kit import HERE, f, text_line, text_width

OUT = os.path.join(HERE, '..', 'svg')
SLATE, STONE, SILVER, GOLD_ON_STONE, WHITE = '#0F1A22', '#ECE8DD', '#C9D1D6', '#A8700A', '#FFFFFF'
METAL = ('<linearGradient id="metal" gradientUnits="userSpaceOnUse" x1="0" y1="{y1}" x2="0" y2="{y2}"><stop offset="0" stop-color="#F7FAFB"/>'
         '<stop offset=".45" stop-color="#C9D2D8"/><stop offset="1" stop-color="#8794A0"/></linearGradient>')
ORO = ('<radialGradient id="oro" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#FFF3C4"/><stop offset=".45" stop-color="#EDB73F"/>'
       '<stop offset="1" stop-color="#99690F"/></radialGradient>')
SILVER_AND_GOLD = METAL.format(y1=60, y2=940) + ORO
BALL = {'seal': (500, 538, 34 * 1.06), 'head': (500, 548, 34), 'small': (500, 548, 44)}
BOX = {'seal': '0 0 1000 1000', 'head': '160 216 680 680', 'small': '160 216 680 680'}


def drawing(kind, ball):
    """The shape as a mask: white is emblem, black is cut out. ball: the mask colour of the ball."""
    if kind == 'seal':
        return janus.seal('#fff', '#000', ball)
    return janus.head('#fff', '#000', ball, small=(kind == 'small'))


def make(kind, paint, ball_paint=None, disc=None, defs=''):
    """paint: fill of the emblem. ball_paint: fill of the gold ball, or None for a one-ink file. disc: colour of a ground disc, or None."""
    o = (f'<defs>{defs}<mask id="shape" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><rect width="1000" height="1000" fill="#000"/>'
         f'{drawing(kind, "#000" if ball_paint else "#fff")}</mask></defs>')
    if disc:
        o += f'<circle cx="500" cy="500" r="486" fill="{disc}"/>'
    o += f'<rect width="1000" height="1000" fill="{paint}" mask="url(#shape)"/>'
    if ball_paint:
        cx, cy, r = BALL[kind]
        o += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{ball_paint}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BOX[kind]}" role="img" aria-label="Artificial Institutions emblem: Janus">{o}</svg>'


def lockup(paint, ball_paint, defs=''):
    """The head beside the name. The name is set in Saira SemiBold and kept as outlines."""
    size, track = 150, 21
    width = 40 + 440 + 64 + text_width('INSTITUTIONS', size, track) + 40
    k = 440 / 680
    o = (f'<defs>{defs}<mask id="shape" maskUnits="userSpaceOnUse" x="0" y="0" width="{f(width)}" height="520"><rect width="{f(width)}" height="520" fill="#000"/>'
         f'<g transform="translate(40,40) scale({k}) translate(-160,-216)">{janus.head("#fff", "#000", "#000" if ball_paint else "#fff")}</g></mask></defs>'
         f'<rect width="{f(width)}" height="520" fill="{paint}" mask="url(#shape)"/>')
    if ball_paint:
        o += f'<circle cx="{f(40 + (500 - 160) * k)}" cy="{f(40 + (548 - 216) * k)}" r="{f(34 * k)}" fill="{ball_paint}"/>'
    name_paint = SILVER if paint.startswith('url') else paint
    x = 40 + 440 + 64
    o += f'<path d="{text_line("ARTIFICIAL", size, x, 232, track)}{text_line("INSTITUTIONS", size, x, 392, track)}" fill="{name_paint}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(width)} 520" role="img" aria-label="Artificial Institutions">{o}</svg>'


def files():
    out = {
        'seal-slate': make('seal', 'url(#metal)', 'url(#oro)', SLATE, SILVER_AND_GOLD),
        'seal-stone': make('seal', SLATE, GOLD_ON_STONE, STONE),
        'seal-silver': make('seal', 'url(#metal)', 'url(#oro)', None, SILVER_AND_GOLD),
        'seal-ink': make('seal', SLATE),
        'seal-white': make('seal', WHITE),
        'lockup-silver': lockup('url(#metal)', 'url(#oro)', METAL.format(y1=0, y2=520) + ORO),
        'lockup-slate': lockup(SLATE, GOLD_ON_STONE),
        'lockup-ink': lockup(SLATE, None),
        'lockup-white': lockup(WHITE, None),
    }
    for kind, stem in (('head', 'head'), ('small', 'head-small')):
        out[f'{stem}-silver'] = make(kind, 'url(#metal)', 'url(#oro)', None, SILVER_AND_GOLD)
        out[f'{stem}-slate'] = make(kind, SLATE, GOLD_ON_STONE)
        out[f'{stem}-ink'] = make(kind, SLATE)
        out[f'{stem}-white'] = make(kind, WHITE)
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    made = files()
    for name, text in made.items():
        with open(os.path.join(OUT, f'{name}.svg'), 'w') as fh:
            fh.write(text + '\n')
    print(len(made), 'files written to', os.path.normpath(OUT))
