#!/usr/bin/env python3
"""Medya Releases'te saklanir, git'te yalnizca .yayin/liste.txt satiri durur: `tarih etiket boyut sha256 yol`.

  ekle ETIKET TARIH KLASOR DOSYA... [--degistir]
        Dosyalari ETIKET surumune yukler ve listeye yazar. TARIH: paylasim gunu (YYYY-MM-DD).
        Sonra: git add .yayin/liste.txt && git commit && git pull --rebase && git push
        Adres: https://uluslaraisik.github.io/kosetasi-medya/KLASOR/DOSYA
  yap SITE [BUGUN]
        (GitHub Actions) gecmis 7 gun + onumuzdeki 4-6 haftanin dosyalarini SITE'ye indirir."""
import sys, os, re, json, hashlib, subprocess, tempfile, shutil, datetime as D
R = os.environ.get('GITHUB_REPOSITORY', 'uluslaraisik/kosetasi-medya')
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'liste.txt')
SINIR, EN_AZ, EN_COK = 900e6, 4, 6
gun = D.date.fromisoformat
ad = lambda y: y.replace('/', '__')

def oku():
    A = {}
    for s in open(L, encoding='utf-8'):
        s = s.strip()
        if s and s[0] != '#':
            t, e, b, h, y = s.split(' ', 4); A[y] = (gun(t), e, int(b), h)
    return A

def yaz(A):
    with open(L, 'w', encoding='utf-8') as f:
        f.write('# tarih etiket boyut sha256 yol\n')
        for y, (t, e, b, h) in sorted(A.items(), key=lambda x: (x[1][0], x[0])): f.write(f'{t} {e} {b} {h} {y}\n')

def gh(*a): return subprocess.run(['gh', *a, '-R', R], capture_output=True, text=True)

def ekle(a):
    deg = '--degistir' in a; a = [x for x in a if x != '--degistir']
    if len(a) < 4: sys.exit(__doc__)
    e, t, k, F = a[0], gun(a[1]), a[2].strip('/'), a[3:]
    A = oku(); is_ = []
    for f in F:
        y = f'{k}/{os.path.basename(f)}'
        if not re.fullmatch(r'[A-Za-z0-9._/-]+', y): sys.exit('Dosya adinda yalnizca A-Z a-z 0-9 . _ - olabilir: ' + y)
        if y in A and not deg: sys.exit('Zaten listede (degistirmek icin --degistir): ' + y)
        if y in A and A[y][1] != e: sys.exit(f'{y} baska surumde: {A[y][1]}')
        d = open(f, 'rb').read(); is_.append((f, y, len(d), hashlib.sha256(d).hexdigest()))
    if gh('release', 'view', e).returncode:
        r = gh('release', 'create', e, '--title', e, '--notes', 'Instagram medyasi', '--latest=false')
        if r.returncode: sys.exit(r.stderr)
    with tempfile.TemporaryDirectory() as g:
        for f, y, b, h in is_:
            p = os.path.join(g, ad(y)); shutil.copy(f, p)
            r = gh('release', 'upload', e, p, *(['--clobber'] if deg else []))
            if r.returncode: sys.exit(r.stderr)
    V = {x['name']: x['size'] for x in json.loads(gh('release', 'view', e, '--json', 'assets').stdout)['assets']}
    for f, y, b, h in is_:
        if V.get(ad(y)) != b: sys.exit('Yukleme eksik: ' + y)
        A[y] = (t, e, b, h); print(f'{t}  https://{R.split("/")[0]}.github.io/{R.split("/")[1]}/{y}')
    yaz(A)

def yap(site, bugun):
    A = oku()
    sec = lambda h: [y for y, v in A.items() if bugun - D.timedelta(7) <= v[0] <= bugun + D.timedelta(7*h)]
    top = lambda S: sum(A[y][2] for y in S)
    h = next((h for h in range(EN_COK, EN_AZ, -1) if top(sec(h)) <= SINIR), EN_AZ); S = sec(h)
    print(f'{bugun}: {h} hafta, {len(S)} dosya, {top(S)/1e6:.0f} MB')
    if top(S) > 990e6: print('::warning::Yayin 1 GB sinirina cok yakin')
    os.makedirs(site, exist_ok=True); open(site + '/.nojekyll', 'w').close()
    open(site + '/index.html', 'w').write('<!doctype html><meta name="robots" content="noindex"><title>medya</title>')
    for y in S:
        t, e, b, s = A[y]; p = os.path.join(site, y); os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run(['curl', '-fsSL', '--retry', '5', '--retry-all-errors', '-o', p, f'https://github.com/{R}/releases/download/{e}/{ad(y)}'], check=True)
        d = open(p, 'rb').read()
        if len(d) != b or hashlib.sha256(d).hexdigest() != s: sys.exit('Dosya bozuk: ' + y)

k = sys.argv[1:2]
if k == ['ekle']: ekle(sys.argv[2:])
elif k == ['yap']: yap(sys.argv[2], gun(sys.argv[3]) if len(sys.argv) > 3 else D.date.today())
else: sys.exit(__doc__)
