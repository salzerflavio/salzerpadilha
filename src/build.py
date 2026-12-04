"""Builds the new Salzer & Padilha site as one self-routing page.
   python3 build.py remote  -> media pulled from flaviosalzer.com / padilhasalzer.com (preview)
   python3 build.py local   -> media from ./media and ./img (for the final upload)"""
import json, base64, sys, html, os

MODE = sys.argv[1] if len(sys.argv) > 1 else 'remote'
ROOT = '/home/claude/duo'
P = json.load(open(f'{ROOT}/content/projects.json'))

BADGES = {"the-ze-theory": ["effie", "lion", "clube"], "green-definition": ["lion"], "followers": ["lion"],
          "spaten-fight-night": ["effie"], "regeneracao": ["clube"], "the-new-tropical": ["clube"],
          "from-zero-to-ze": ["effie"]}
for p in P:
    p['badges'] = BADGES.get(p['slug'], [])

def url(path):
    if not path:
        return ''
    if MODE == 'remote':
        if path.startswith('media/'):
            return 'https://flaviosalzer.com/' + path
        if path.startswith('orig/'):
            return 'https://padilhasalzer.com/' + path[5:]
    return path.replace('orig/', '')

def fix(o):
    if isinstance(o, dict):
        return {k: (url(v) if k in ('src', 'poster', 'hover') and isinstance(v, str) else fix(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [fix(v) for v in o]
    return o

DATA = fix(P)

def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()

if MODE == 'remote':
    FONT_R = f'data:font/woff2;base64,{b64(ROOT + "/orig/fonts/Aktiv_Grotesk_Regular.woff2")}'
    FONT_M = f'data:font/woff2;base64,{b64(ROOT + "/orig/fonts/Aktiv_Grotesk_Medium.woff2")}'
    WM1, WM2 = url('orig/img/wordmark-1-white.png'), url('orig/img/wordmark-2-white.png')
    BADGE = {k: url(f'orig/img/badge-{k}.png') for k in ('lion', 'effie', 'clube')}
    HERO = 'data:video/mp4;base64,' + b64(ROOT + '/content/orig/img/home-stack.mp4')
    CH = 'https://salzerflavio.github.io/salzerpadilha/img/chars/'
    HERO_P = 'data:image/jpeg;base64,' + b64(ROOT + '/content/orig/img/home-stack.jpg')
else:
    FONT_R, FONT_M = 'fonts/Aktiv_Grotesk_Regular.woff2', 'fonts/Aktiv_Grotesk_Medium.woff2'
    WM1, WM2 = 'img/wordmark-1-white.png', 'img/wordmark-2-white.png'
    BADGE = {k: f'img/badge-{k}.png' for k in ('lion', 'effie', 'clube')}
    HERO, HERO_P = 'img/home-stack.mp4', 'img/home-stack.jpg'
    CH = 'img/chars/'

AWARDS = [
    ('Cannes Lions', ['1x Silver — Followers Store (Direct)', '1x Silver — Green Definition (SDG, 2018)', '1x Bronze — Followers Store (Brand Experience & Outdoor)', '1x Bronze — The Zé Theory (Engagement)', '9x Shortlist']),
    ('Effie Brazil & Latam', ['4x Gold — The Zé Theory', '1x Gold — Fanta Guaraná (Product Launch, 2018)', '1x Silver — The Zé Theory', '1x Silver — Zé Delivery', '1x Bronze — Zé Delivery', '1x Bronze — Spaten Fight Night (Content Partnership, 2024)']),
    ('Brazilian Creative Club', ['1x Bronze — The Zé Theory (Film & Social)', '1x Bronze — Look for Earth for Cop30 (Film)', '1x Bronze — The New Tropical - Devassa Mix Tropical (Branded Content, 2021)']),
    ('Clio Awards', ['2x Shortlist — The Zé Theory']),
    ('Promax BDA Latin America', ['2x Gold — Green Definition (2018)']),
    ("The Andy's", ['1x Gold — The Zé Theory']),
    ('Other recognitions', ['Profissionais do Ano — 4x Gold', 'Profissionais do Ano — 7x Shortlist', 'Melhor Comercial do Brasil — 1x Gold', 'Lusófonos — 3x Silver', 'Lusófonos — 2x Bronze', 'Lusófonos — 6x Shortlist', "WPP'ed Cream — 1x Winner (XP Investments, 2019)"]),
    ('Young Lions Health', ['1x Shortlist — Do Nothing (2019)']),
    ('Jury', ['KIAF 2026 — Experience & Activation, PR, DM, Brand Experience Craft, PR Craft, DM Craft', 'Festival Nacional da Criatividade Fenapro', 'FestPro Sinapro CE', 'Colibri Sinapro ES']),
]
awards_html = ''.join(
    f'<div class="aw"><h4>{html.escape(t)}</h4><ul>{"".join(f"<li>{html.escape(i)}</li>" for i in items)}</ul></div>'
    for t, items in AWARDS)

page = open(f'{ROOT}/template.html').read()
for k, v in {'%%FONT_R%%': FONT_R, '%%FONT_M%%': FONT_M, '%%WM1%%': WM1, '%%WM2%%': WM2,
             '%%B_LION%%': BADGE['lion'], '%%B_EFFIE%%': BADGE['effie'], '%%B_CLUBE%%': BADGE['clube'],
             '%%AWARDS%%': awards_html, '%%HERO%%': HERO, '%%HEROM%%': HERO.replace('home-stack.mp4','home-stack-m.mp4'), '%%CH%%': CH, '%%WMP%%': CH.replace('chars/',''), '%%CURV%%': CH.replace('chars/','cursor-vape.png'), '%%HERO_P%%': HERO_P, '%%DATA%%': json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/')}.items():
    page = page.replace(k, v)
os.makedirs(f'{ROOT}/site', exist_ok=True)
out = f'{ROOT}/site/index.html' if MODE == 'local' else f'{ROOT}/site/preview.html'
open(out, 'w').write(page)
print('wrote', out, len(page) // 1024, 'KB')
