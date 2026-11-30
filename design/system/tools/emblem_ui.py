# Pieces of the emblem as the components use them: the head as inline SVG, the round seal of a governing AI,
# the broken ring and the nine-part rule. The drawing itself lives in design/emblem/src; this file only reuses it.
# Run:  python3 design/system/tools/emblem_ui.py   (prints the head, a seal and the rule, to paste into markup)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'emblem', 'src'))
import janus
from kit import COLLEGES, arc_band, f
_n = [0]
def uid():
    _n[0] += 1; return f'e{_n[0]}'

def head(size=44, small=False, label='Artificial Institutions'):
    """The head of the emblem as inline SVG. It takes the text colour; the ball takes the token `ball`."""
    k = uid(); r = 44 if small else 34
    shape = janus.head('#fff', '#000', '#000', small=small)
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg class="ai-emblem" viewBox="160 216 680 680" width="{size}" height="{size}" {aria}><defs><mask id="{k}" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000">'
            f'<rect width="1000" height="1000" fill="#000"/>{shape}</mask></defs><rect x="160" y="216" width="680" height="680" fill="currentColor" mask="url(#{k})"/>'
            f'<circle class="ai-emblem__ball" cx="500" cy="548" r="{r}"/></svg>')

def ring(cx, cy, r0, r1, fill='currentColor'):
    k = (360 - 3.0 * len(COLLEGES)) / sum(COLLEGES); a = 1.5; out = ''
    for n in COLLEGES:
        out += f'<path d="{arc_band(cx, cy, r0, r1, a, a + n * k)}" fill="{fill}"/>'; a += n * k + 3.0
    return out

def seal(code='ITA', serial='0047', year='2026', cls='ai-seal', label=None):
    """The seal of a governing AI: round, in the manner of the emblem's band. Colour comes from the text colour, type from the stylesheet."""
    label = label or f'Seal of a governing AI: {code}, number {serial}, {year}'
    return (f'<svg class="{cls}" viewBox="0 0 300 300" role="img" aria-label="{label}"><circle cx="150" cy="150" r="141" fill="none" stroke="currentColor" stroke-width="9"/>'
            f'{ring(150, 150, 119, 127)}'
            f'<text class="code" x="153" y="106" text-anchor="middle" font-size="26" letter-spacing="6">{code}</text>'
            f'<text class="serial" x="152" y="174" text-anchor="middle" font-size="58" letter-spacing="3">{serial}</text>'
            f'<text class="year" x="152" y="212" text-anchor="middle" font-size="24" letter-spacing="4">{year}</text></svg>')

def nine_gradient(gap=1.1):
    """The nine-part rule as a CSS gradient: nine segments as long as the nine colleges, in the current colour."""
    unit = (100 - gap * (len(COLLEGES) - 1)) / sum(COLLEGES); x = 0; stops = []
    for i, n in enumerate(COLLEGES):
        e = x + n * unit
        stops.append(f'currentColor {x:.2f}% {e:.2f}%')
        if i < len(COLLEGES) - 1: stops.append(f'transparent {e:.2f}% {e + gap:.2f}%')
        x = e + gap
    return 'linear-gradient(90deg, ' + ', '.join(stops) + ')'

if __name__ == '__main__':
    print('<!-- head, 48px -->'); print(head(48))
    print('<!-- head, small sizes -->'); print(head(24, small=True))
    print('<!-- seal -->'); print(seal('ITA', '0047', '2026'))
    print('/* nine-part rule */'); print(nine_gradient())
