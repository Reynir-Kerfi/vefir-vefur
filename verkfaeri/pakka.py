# Pakkar myndum úr þrívíddinni fyrir vefinn: python3 verkfaeri/pakka.py <mappa með ut-myndum>   (þarf pillow og numpy)
import sys, json, glob, os; from PIL import Image, ImageFilter, ImageEnhance; import numpy as np
U = sys.argv[1]; M = 'myndir/'; HUS = dict(strengir='gitar', amma='hekl', lopi='prjon', afl='styrkur', kyrrd='yoga', thor='vedur', kontor='bokhald', verk='kerfi')
def litir(im, nott): return ImageEnhance.Color(im).enhance(1.12 if nott else 1.22)
def vig(x, y, nott): return 1 - ((x - .5) ** 2 + (y - .5) ** 2) * (.55 if nott else .28)
def vinna(i, nott): # ljómi, mildir jaðrar og dýpri litir
    a = np.asarray(Image.open(i).convert('RGB')).astype('f') / 255; h, w, _ = a.shape
    b = Image.fromarray((np.clip((a - (.62 if nott else .86)) * (1.7 if nott else 1.2), 0, 1) * 255).astype('u1')); g = 0
    for s, k in ((w / 300, .55), (w / 90, .5), (w / 30, .35)): g = g + np.asarray(b.filter(ImageFilter.GaussianBlur(s))).astype('f') / 255 * k
    a = 1 - (1 - a) * (1 - np.clip(g * (np.array([1, .86, .66]) if nott else 1), 0, 1)); Y, X = np.mgrid[0:h, 0:w]
    return litir(Image.fromarray((np.clip(a * vig(X / w, Y / h, nott)[..., None], 0, 1) * 255).astype('u1')), nott)
def lag(i, nott, x=.5, y=.5): # gegnsæ mynd: sömu litir og kortið á þessum stað
    im = Image.open(i).convert('RGBA'); al = im.getchannel('A'); c = litir(im.convert('RGB').point(lambda v: round(v * vig(x, y, nott))), nott); c.putalpha(al); return c
ST = {}
for n in ('breitt', 'hatt'):
    if not os.path.exists(f'{U}/{n}.json'): continue
    d = json.load(open(f'{U}/{n}.json'))
    for l in ('dagur', 'kvold'):
        nt = l == 'kvold'; im = vinna(f'{U}/{n}-{l}.png', nt); im.save(f'{M}{n}-{l}.webp', quality=84, method=6); d['B'], d['H'] = im.size
        for i, b in enumerate(d['batar']):
            if b: lag(f'{U}/{n}-{l}-batur{i}.png', nt, b[0] + b[2] / 2, b[1] + b[3] / 2).save(f'{M}{n}-{l}-batur{i}.webp', quality=86, method=6)
        for s in (0, 180):
            m = lag(f'{U}/{n}-{l}-madur{s}.png', nt); m = m.crop(m.getbbox()); m.save(f'{M}{n}-{l}-madur{s}.webp', quality=86); d['madur'] = [round(m.height / 3 / im.height / d['stigur'][5][2], 4), round(m.width / m.height, 4)]
    toppur = .42; c = lag(f'{U}/{n}-sky.png', False); c.crop((0, 0, c.width, round(c.height * toppur))).save(f'{M}{n}-sky.webp', quality=82)
    a = Image.open(f'{U}/{n}-nordurljos.png').convert('RGB'); a.crop((0, 0, a.width, round(a.height * toppur))).save(f'{M}{n}-nordurljos.webp', quality=80)
    h = Image.open(f'{U}/{n}-himinn.png').getchannel('A').point(lambda v: 255 - v); h = h.crop((0, 0, h.width, round(h.height * toppur))); g = Image.new('RGBA', h.size); g.putalpha(h); g.save(f'{M}{n}-himinn.webp', quality=60)
    d['toppur'] = toppur; ST[n] = d
open('stadir.js', 'w').write('// Búið til af verkfaeri/pakka.py\nexport const STADIR = ' + json.dumps(ST, separators=(',', ':')) + ';\n')
for k, s in HUS.items():
    for l in ('dagur', 'kvold'):
        if os.path.exists(f := f'{U}/{k}-{l}.png'):
            im = vinna(f, l == 'kvold'); im.save(f'{M}hus-{s}-{l}.webp', quality=82, method=6)
            if l == 'dagur': w, h = im.size; im.crop((0, 0, round(w * .84), round(w * .56))).resize((480, 320), 1).save(f'{M}{s}.jpg', quality=84)
    if os.path.exists(f := f'{U}/inni-{k}.png'): vinna(f, k == 'thor').save(f'{M}inni-{s}.webp', quality=82, method=6)
if 'breitt' in ST: im = Image.open(M + 'breitt-dagur.webp'); w, h = im.size; im.crop((round(w * .06), round(h * .05), round(w * .94), round(h * .05) + round(w * .88 * .525))).resize((1200, 630), 1).convert('RGB').save(M + 'deiling.jpg', quality=86)
