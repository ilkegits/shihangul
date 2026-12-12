# ShiHangul's app icons: Shi Shi peeking up, purple mane on light pink (ilkem, 2026-12-12: "go with the purple tone, and the
# background should be like light pink"). The drawing is the apps' shared one (HANZI/logo-options/build2.py, the app's own shiFace()).
#   python -X utf8 tools/icons/make_icons.py <scratch folder> [--preview]
import subprocess, os, sys
from PIL import Image, ImageDraw
SRC = 'C:/Users/ilkem/HANZI/logo-options/build2.py'
exec(open(SRC, encoding='utf-8').read().split("G=[]")[0])
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
TMP = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'icons')
BG, MANE_C, LINE_C, HORN_C = '#FFDDEA', '#B592FF', '#5E35C2', '#F3ECFF'
purple = lambda g, mane=MANE_C, line=LINE_C, horn=HORN_C: g.replace('#FFD15C', mane).replace('#A86A0C', line).replace('#F4C14E', horn)
def art(safe=False, bg=BG, f=purple):
    g = shi('peek', 100, 130.4, 1.136) if safe else shi('peek', 100, 138, 1.42)
    return f'<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg"><!-- ShiHangul app icon: Shi Shi peeking up, purple mane on light pink{" (maskable: art inside the safe zone)" if safe else ""} --><rect width="200" height="200" fill="{bg}"/>{f(g)}</svg>'
def shot(svg, name, n=1024):
    h = os.path.join(TMP, name + '.html'); p = os.path.join(TMP, name + '.png')
    open(h, 'w', encoding='utf-8').write(f'<!doctype html><style>html,body{{margin:0}}svg{{display:block;width:{n}px;height:{n}px}}</style>{svg}')
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2', f'--window-size={n},{n}', f'--screenshot={p}', 'file:///' + h.replace(chr(92), '/')], capture_output=True, timeout=120)
    return Image.open(p).convert('RGB')
if '--preview' in sys.argv:
    VARS_ = [('#FFDDEA', '#B592FF', '#5E35C2', '#F3ECFF'), ('#FFDDEA', '#CDB8FF', '#6B43C9', '#FFFFFF'), ('#FFE3EE', '#9B6BFF', '#4B24A8', '#F3ECFF'), ('#FFD3E4', '#A98BFF', '#5A31BE', '#FFF4FA')]
    ims = [shot(art(bg=b, f=lambda g, a=m_, b2=l_, c=h_: purple(g, a, b2, c)), f'pv{i}', 256) for i, (b, m_, l_, h_) in enumerate(VARS_)]
    sh = Image.new('RGB', (512 * len(ims) + 20 * (len(ims) - 1), 512), '#fff')
    for i, im in enumerate(ims): sh.paste(im, (i * 532, 0))
    sh.save(os.path.join(TMP, 'icon-preview.png')); sys.exit()
full = art(); safe = art(True)
open(os.path.join(OUT, 'app-icon.svg'), 'w', encoding='utf-8', newline='\n').write(full + '\n')
F_ = shot(full, 'hangul-full'); S_ = shot(safe, 'hangul-safe'); assert F_.size == (2048, 2048), F_.size
rs = lambda im, n: im.resize((n, n), Image.LANCZOS)
rs(F_, 192).save(os.path.join(OUT, 'icon-192.png'), optimize=True)
rs(F_, 512).save(os.path.join(OUT, 'icon-512.png'), optimize=True)
rs(F_, 180).save(os.path.join(OUT, 'apple-touch-icon.png'), optimize=True)
rs(S_, 512).save(os.path.join(OUT, 'icon-maskable.png'), optimize=True)
mask_ = Image.new('L', (2048, 2048), 0); ImageDraw.Draw(mask_).rounded_rectangle((0, 0, 2047, 2047), radius=int(2048 * .225), fill=255)
fav = F_.convert('RGBA'); fav.putalpha(mask_); rs(fav, 64).save(os.path.join(OUT, 'favicon-64.png'), optimize=True)
print('icons written to', OUT)
