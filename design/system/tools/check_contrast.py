# Checks that every text colour holds its contrast on the grounds it is meant for, in both themes.
# Run:  python3 design/system/tools/check_contrast.py   (exits with an error if a pair fails)
import json, os, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(here, 'tokens.json')))['color']
themes = [t['id'] for t in T['themes']]
def val(name, theme, depth=0):
    v = next(c['value'] for c in T['tokens'] if c['name'] == name)
    v = v if isinstance(v, str) else v.get(theme, v[themes[0]])
    return val(v[1:-1], theme, depth + 1) if v.startswith('{') and depth < 16 else v
def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
TEXT = [('text', 3), ('text-quiet', 3), ('accent-text', 2), ('gain', 2), ('loss', 2), ('crisis', 2)]   # token, on how many of the grounds
GROUNDS = ['ground', 'ground-raised', 'ground-band']
# a fill and the colour of the words set on it
FILLS = [('accent', 'on-accent'), ('gold', 'on-accent'), ('event-decision', 'on-event'), ('event-unrest', 'on-event'), ('event-accord', 'on-event'),
         ('event-war', 'on-event-dark'), ('event-prosperity', 'on-event-dark'), ('event-poverty', 'on-event-dark'),
         ('stone', 'slate'), ('silver', 'slate'), ('ember', 'slate'), ('ash', 'slate'), ('text', 'ground')]
bad = []
for th in themes:
    for name, n in TEXT:
        for g in GROUNDS[:n]:
            r = ratio(val(name, th), val(g, th))
            if r < 4.5: bad.append(f'{th}: {name} on {g} is {r:.2f}, needs 4.5')
    for name in ('rule-strong', 'focus', 'ball'):          # things that are seen, not read: 3 to 1
        for g in GROUNDS[:2]:
            r = ratio(val(name, th), val(g, th))
            if r < 3: bad.append(f'{th}: {name} on {g} is {r:.2f}, needs 3')
    r = ratio(val('ball-on-text', th), val('text', th))     # the ball on a plate in the text colour, as on the button
    if r < 3: bad.append(f'{th}: ball-on-text on text is {r:.2f}, needs 3')
    for i in range(1, 7):
        r = ratio(val(f'data-{i}', th), val('ground', th))
        if r < 3: bad.append(f'{th}: data-{i} on ground is {r:.2f}, needs 3')
    for fill, on in FILLS:
        r = ratio(val(fill, th), val(on, th))
        if r < 4.5: bad.append(f'{th}: {on} on {fill} is {r:.2f}, needs 4.5')
dark = themes[-1]
r = ratio(val('gain', dark), val('loss', dark))             # gain and loss must differ without colour too
if r < 2: bad.append(f'{dark}: gain and loss differ in lightness by {r:.2f}, needs 2')
print('\n'.join(bad) if bad else f'All pairs hold, in {len(themes)} themes. Gain against loss on {dark}: {r:.2f}.')
sys.exit(1 if bad else 0)
