# Writes tokens.css from tokens.json. Run it after every change to tokens.json:  python3 design/system/tools/compile_css.py
import json, os
def compile_css(tokens, title, font_base='fonts/'):
    th = [t['id'] for t in tokens['color']['themes']]
    v = lambda x: f'var(--{x[1:-1]})' if x.startswith('{') else x
    first, rest = [], {t: [] for t in th[1:]}
    for c in tokens['color']['tokens']:
        val = c['value']
        if isinstance(val, str): first.append(f"  --{c['name']}: {v(val)};")
        else:
            first.append(f"  --{c['name']}: {v(val[th[0]])};")
            for t in th[1:]:
                if t in val: rest[t].append(f"  --{c['name']}: {v(val[t])};")
    out = [f'/* {title} — generated from tokens.json */', f':root, [data-theme="{th[0]}"] {{', *first, '}']
    for t in th[1:]: out += [f'[data-theme="{t}"] {{', *rest[t], '}']
    root = []
    for fam, body in tokens.items():
        if fam in ('name', 'version', 'color', 'type') or not isinstance(body, dict): continue
        root += [f"  --{t['name']}: {t['value']};" for t in body['tokens']]
    root += [f"  --font-{k}: {s};" for k, s in tokens['type']['families'].items()]
    out += [':root {', *root, '}']
    for g in tokens['type']['groups']:
        for s in g['styles']:
            fam = s.get('family', g['family'])
            d = [f"font-family: var(--font-{fam})", f"font-size: {s['fontSize']}", f"line-height: {s['lineHeight']}", f"font-weight: {s['fontWeight']}"]
            if 'letterSpacing' in s: d.append(f"letter-spacing: {s['letterSpacing']}")
            if 'fontStyle' in s: d.append(f"font-style: {s['fontStyle']}")
            out.append(f".{s['name']} {{ {'; '.join(d)}; }}")
    for f in tokens['type']['fonts']:
        out.append(f"@font-face {{ font-family: \"{f['family']}\"; src: url(\"{font_base}{f['file'].split('/')[-1]}\") format(\"woff2\"); font-weight: {f['weight']}; font-style: {f.get('style', 'normal')}; font-display: swap; }}")
    return '\n'.join(out) + '\n'
if __name__ == '__main__':
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    t = json.load(open(os.path.join(here, 'tokens.json')))
    open(os.path.join(here, 'tokens.css'), 'w').write(compile_css(t, t['name']))
