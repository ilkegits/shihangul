import json, sys
d = json.load(open('split.json', encoding='utf-8'))
chars = sys.argv[1]; out = sys.argv[2]
cols = ['#E4573D','#2E86DE','#27AE60','#F39C12','#8E44AD','#16A085','#D35400','#C0392B','#2C3E50','#7F8C8D','#E84393','#00B894']
W = 12; g = ''
for i, ch in enumerate(c for c in chars if c in d):
    x, y = i % W * 110 + 10, i // W * 110 + 10; r = d[ch]
    g += f'<rect x="{x}" y="{y}" width="100" height="100" fill="#fff" stroke="#ddd"/><g transform="translate({x} {y}) scale({100/1024}) translate(0 900) scale(1 -1)">'
    g += ''.join(f'<path d="{p}" fill="{cols[k % 12]}" fill-opacity=".8"/>' for k, p in enumerate(r['strokes']))
    g += ''.join(f'<polyline points="{" ".join(f"{a},{b}" for a, b in m)}" fill="none" stroke="#000" stroke-width="10"/><circle cx="{m[-1][0]}" cy="{m[-1][1]}" r="16"/>' for m in r['medians'])
    g += '</g>'
n = len([c for c in chars if c in d]); H = (n + W - 1) // W * 110 + 20
open(out, 'w', encoding='utf-8').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*110+10}" height="{H}"><rect width="100%" height="100%" fill="#f4f4f4"/>{g}</svg>')
