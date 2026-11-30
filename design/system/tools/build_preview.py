# Writes preview.html: one page with every component, and a switch between the two themes.
# Run it after changing any components/<Name>/preview.html:  python3 design/system/tools/build_preview.py
import json, os, re
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
themes = [(t['id'], t['name']) for t in json.load(open(os.path.join(here, 'tokens.json')))['color']['themes']]
GROUPS = ['Brand', 'Actions', 'Inputs', 'Display', 'Game', 'Record', 'Broadcast']
def card(name):
    marker, html = open(os.path.join(here, 'components', name, 'preview.html')).read().split('\n', 1)
    m = re.search(r'group="([^"]*)"', marker)
    html = html.replace('../../../emblem/', '../emblem/')      # paths are written from the component's folder
    return (m.group(1) if m else ''), html
names = sorted(n for n in os.listdir(os.path.join(here, 'components')) if os.path.isdir(os.path.join(here, 'components', n)))
cards = {n: card(n) for n in names}
order = ['Cover'] + [n for g in GROUPS for n in names if cards[n][0] == g and n != 'Cover']
order += [n for n in names if n not in order]
body = ''.join(f'<section><h2>{n}</h2><div class="frame">{cards[n][1].strip()}\n</div></section>\n' for n in order)
a, b = themes[0], themes[1]
page = f'''<!doctype html>
<html lang="en" data-theme="{a[0]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Artificial Institutions: every component</title>
<link rel="stylesheet" href="tokens.css">
<link rel="stylesheet" href="components.css">
<style>
body{{margin:0;background:var(--ground);color:var(--text);font-family:var(--font-text)}}
header{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:16px 24px;border-bottom:1px solid var(--rule)}}
h2{{margin:24px 24px 8px;font:400 12px/16px var(--font-number);letter-spacing:.08em;text-transform:uppercase;color:var(--text-quiet)}}
.frame{{margin:0 24px;overflow-x:auto;outline:1px dashed var(--rule)}}
</style>
</head>
<body>
<header><span class="ai-label">Every component, in the theme chosen here</span><button class="ai-button ai-button--quiet" id="t">Switch to {b[0]}</button></header>
{body}<script>
document.getElementById('t').onclick = function () {{ var h = document.documentElement, second = h.dataset.theme === '{b[0]}'; h.dataset.theme = second ? '{a[0]}' : '{b[0]}'; this.textContent = second ? 'Switch to {b[0]}' : 'Switch to {a[0]}'; }};
</script>
</body>
</html>
'''
open(os.path.join(here, 'preview.html'), 'w').write(page)
print(f'preview.html: {len(order)} blocks, themes {a[0]} and {b[0]}')
