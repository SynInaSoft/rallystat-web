# -*- coding: utf-8 -*-
"""RallyStat 소개 페이지 11개 언어 + robots.txt + sitemap.xml 생성.

스토어 설명(정의 문장·기능 목록·맺음말)은 앱 저장소의 store/aso/copy_<버전>.<locale>.json을 그대로 읽어
스토어와 같은 주장을 하게 한다. 새 문장(한눈에 보기·질문형 소제목·FAQ)은 l10n.py.
실행: python -I _gen/build.py  (rallystat-web 폴더에서, 앱 저장소는 ../volleyball-coach)
_gen/ 은 밑줄로 시작해 GitHub Pages(Jekyll)가 공개하지 않는다.
"""
import html
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l10n import L  # noqa: E402
from compare_l10n import APPS, GLOBAL, LOCAL, C  # noqa: E402
from media import captions, SHOT_W  # noqa: E402
import body_fix  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(os.path.dirname(ROOT), 'volleyball-coach')
BASE = 'https://syninasoft.github.io/rallystat-web/'
TODAY = '2026-12-15'  # 소개 페이지 갱신일(sitemap lastmod·JSON-LD dateModified)
CMP_DATE = '2026-12-15'  # 비교 페이지 갱신일(RallyStat 줄만, 다른 앱 사실은 10-27 확인)
PRINT_URL = 'https://syninasoft.github.io/rallyboard-web/volleyball-rotation-sheets.html'
ASC_ID = '6790425777'
PKG = 'com.syninasoft.volleyballcoach'

# 페이지 순서 = 언어 메뉴 순서. (코드, hreflang, html lang, 스토어 문구 파일, App Store 나라, Play hl, 언어 이름)
LANGS = [
    ('en', 'en', 'en', 'en-US', 'us', 'en', 'English'),
    ('es', 'es', 'es', 'es-ES', 'es', 'es', 'Español'),
    ('pt', 'pt', 'pt-BR', 'pt-BR', 'br', 'pt-BR', 'Português'),
    ('tr', 'tr', 'tr', 'tr', 'tr', 'tr', 'Türkçe'),
    ('fr', 'fr', 'fr', 'fr-FR', 'fr', 'fr', 'Français'),
    ('ja', 'ja', 'ja', 'ja', 'jp', 'ja', '日本語'),
    ('ko', 'ko', 'ko', 'ko', 'kr', 'ko', '한국어'),
    ('de', 'de', 'de', 'de-DE', 'de', 'de', 'Deutsch'),
    ('it', 'it', 'it', 'it', 'it', 'it', 'Italiano'),
    ('pl', 'pl', 'pl', 'pl', 'pl', 'pl', 'Polski'),
    ('ru', 'ru', 'ru', 'ru', 'ru', 'ru', 'Русский'),
]


def page_name(code):
    return 'index.html' if code == 'en' else 'index.%s.html' % code


def url(code):
    return BASE if code == 'en' else BASE + page_name(code)


def cmp_name(code):
    return 'compare.html' if code == 'en' else 'compare.%s.html' % code


def cmp_url(code):
    return BASE + cmp_name(code)


# 화면에 보이는 '마지막 수정일'(11-18). (머리말, 월 이름 12개, 날짜 형식)
_M = {
    'en': ('Last updated', 'January February March April May June July August September October November December', '{m} {d}, {y}'),
    'es': ('Última actualización', 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre', '{d} de {m} de {y}'),
    'pt': ('Última atualização', 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro', '{d} de {m} de {y}'),
    'tr': ('Son güncelleme', 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık', '{d} {m} {y}'),
    'fr': ('Dernière mise à jour', 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre', '{d} {m} {y}'),
    'ja': ('最終更新日', '', '{y}年{n}月{d}日'),
    'ko': ('마지막 수정', '', '{y}년 {n}월 {d}일'),
    'de': ('Zuletzt aktualisiert', 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember', '{d}. {m} {y}'),
    'it': ('Ultimo aggiornamento', 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre', '{d} {m} {y}'),
    'pl': ('Ostatnia aktualizacja', 'stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia', '{d} {m} {y}'),
    'ru': ('Последнее обновление', 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря', '{d} {m} {y} г.'),
}


def updated_line(code):
    head, months, fmt = _M[code]
    y, n, d = (int(x) for x in TODAY.split('-'))
    m = months.split()[n - 1] if months else ''
    sep = '：' if code == 'ja' else (' : ' if code == 'fr' else ': ')
    return '<p class="updated">%s%s<time datetime="%s">%s</time></p>' % (
        esc(head), sep, TODAY, esc(fmt.format(y=y, n=n, d=d, m=m)))


OG_W, OG_H = 1024, 500  # 스크린샷/play/<lang>/feature-graphic.png
OG_LOCALE = {'en': 'en_US', 'es': 'es_ES', 'pt': 'pt_BR', 'tr': 'tr_TR', 'fr': 'fr_FR', 'ja': 'ja_JP',
             'ko': 'ko_KR', 'de': 'de_DE', 'it': 'it_IT', 'pl': 'pl_PL', 'ru': 'ru_RU'}


def share_tags(code, alt):
    """og:image·twitter:card. alt = 공유 이미지 설명(피처 그래픽 = 앱 이름 + 한 줄)."""
    img = BASE + 'img/og-%s.jpg' % code
    others = ''.join('\n<meta property="og:locale:alternate" content="%s">' % OG_LOCALE[x[0]]
                     for x in LANGS if x[0] != code)
    return ('<meta property="og:locale" content="%s">%s\n'
            '<meta property="og:image" content="%s">\n'
            '<meta property="og:image:width" content="%d">\n<meta property="og:image:height" content="%d">\n'
            '<meta property="og:image:alt" content="%s">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<meta name="twitter:image" content="%s">\n<meta name="twitter:image:alt" content="%s">'
            % (OG_LOCALE[code], others, img, OG_W, OG_H, esc(alt), img, esc(alt)))


def shots_html(code):
    h = round(2796 * SHOT_W / 1290)
    figs = ''.join('<img src="img/%s-shot-%d.webp" width="%d" height="%d" alt="%s" loading="%s" decoding="async">'
                   % (code, n, SHOT_W, h, esc(body_fix.fix(code, alt)), 'eager' if i == 0 else 'lazy', )
                   for i, (n, alt) in enumerate(captions()[code]))
    return '<div class="shots">%s</div>' % figs


def esc(s):
    return html.escape(s, quote=True)


def store_copy(locale):
    p = os.path.join(APP, 'store', 'aso', 'copy_1.1.1.%s.json' % locale)
    return json.load(io.open(p, encoding='utf-8'))


def sections(desc):
    """스토어 설명 → (첫 문단, [(제목, [항목])], 맺음말). 6번째 문단(기기·언어 줄)은 쓰지 않는다 — 웹은 Android도 있다."""
    # 10-27 GEO 보강으로 포지셔닝 문단·현지어 지원·웹 주소 문단이 더해졌다 → 목록 문단(• 항목)만 골라 쓴다
    paras = [p.strip() for p in desc.split('\n\n') if p.strip()]
    secs = []
    for p in paras[1:-1]:
        lines = p.split('\n')
        items = [x[1:].strip() for x in lines[1:] if x.startswith('•')]
        if items:
            secs.append((lines[0].strip(), items))
    assert len(secs) == 5, len(secs)
    return paras[0], secs, paras[-1]


CSS = """
:root{--bg:#F7F8FA;--card:#FFFFFF;--ink:#16233B;--soft:#4A5872;--line:#DDE3EC;--accent:#FFB703;--accentInk:#1B1300;--link:#0B5CAD}
@media (prefers-color-scheme:dark){:root{--bg:#0F1726;--card:#172238;--ink:#EEF2F8;--soft:#AEB9CC;--line:#2A3956;--accent:#FFB703;--accentInk:#1B1300;--link:#8CC4FF}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,"Segoe UI",Roboto,"Apple SD Gothic Neo","Malgun Gothic","Hiragino Sans","Noto Sans",sans-serif;line-height:1.65;font-size:17px}
main{max-width:760px;margin:0 auto;padding:28px 16px 64px}
nav.langs{font-size:14px;color:var(--soft);display:flex;flex-wrap:wrap;gap:4px 12px;margin-bottom:24px}
nav.langs a{color:var(--link);text-decoration:none}
nav.langs b{color:var(--ink)}
h1{font-size:30px;line-height:1.25;margin:0 0 12px}
h2{font-size:21px;line-height:1.35;margin:36px 0 10px}
h3{font-size:17px;margin:20px 0 6px}
p.lead{font-size:19px;margin:0 0 20px}
.stores{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0 8px}
.stores a{display:inline-block;padding:12px 18px;border-radius:12px;background:var(--ink);color:var(--bg);text-decoration:none;font-weight:700}
.stores a.play{background:var(--accent);color:var(--accentInk)}
p.updated{font-size:14px;color:var(--soft);margin:0 0 16px}
.shots{display:flex;gap:12px;margin:24px 0 8px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch}
.shots img{flex:0 0 calc((100% - 24px)/3);min-width:150px;max-width:100%;height:auto;border-radius:14px;border:1px solid var(--line);scroll-snap-align:start;background:var(--card)}
.glance{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:6px 20px 10px}
ul{padding-left:22px;margin:8px 0}
li{margin:4px 0}
.faq dt{font-weight:700;margin-top:16px}
.faq dd{margin:4px 0 0}
footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:14px;color:var(--soft)}
footer a{color:var(--link)}
a{color:var(--link)}
"""


def jsonld(code, t, copy, lead):
    app = {
        '@context': 'https://schema.org',
        '@type': 'SoftwareApplication',
        'name': 'RallyStat',
        'alternateName': sorted({store_copy(lc[3])['title'] for lc in LANGS} | {'랠리스탯'}),
        'description': lead,
        'url': url(code),
        'applicationCategory': 'SportsApplication',
        'operatingSystem': 'iOS, iPadOS, Android',
        'availableOnDevice': 'iPhone, iPad, Android',
        'inLanguage': ['en', 'ko', 'ja', 'it', 'pl', 'tr', 'pt-BR', 'ru', 'fr', 'de', 'es'],
        'sameAs': ['https://apps.apple.com/app/id%s' % ASC_ID,
                   'https://play.google.com/store/apps/details?id=%s' % PKG],
        'dateModified': TODAY,
        'downloadUrl': ['https://apps.apple.com/app/id%s' % ASC_ID,
                        'https://play.google.com/store/apps/details?id=%s' % PKG],
        'offers': [
            {'@type': 'Offer', 'name': 'RallyStat', 'price': '0', 'priceCurrency': 'USD'},
            {'@type': 'Offer', 'name': 'RallyStat Pro (one-time purchase)', 'price': '14.99', 'priceCurrency': 'USD'},
            {'@type': 'Offer', 'name': 'Rally Cloud (optional subscription, monthly)', 'price': '1.99', 'priceCurrency': 'USD'},
            {'@type': 'Offer', 'name': 'Rally Cloud (optional subscription, yearly)', 'price': '14.99', 'priceCurrency': 'USD'},
        ],
        'publisher': {'@type': 'Organization', 'name': 'SynIna Soft', 'url': 'https://syninasoft.github.io/',
                      'email': 'syninasoft@gmail.com'},
    }
    faq = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'inLanguage': LANGS[[x[0] for x in LANGS].index(code)][2],
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['qa'] + t['faq']],
    }
    dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1).replace('</', '<\\/')
    return ('<script type="application/ld+json">\n%s\n</script>\n<script type="application/ld+json">\n%s\n</script>'
            % (dump(app), dump(faq)))


def web_copy(code):
    """11-18 body_fix: 제목·설명 A안, 본문 '탭 한 번'·em dash 정리(원본 문구 파일은 그대로)."""
    f = lambda x: body_fix.fix(code, x)
    t = dict(L[code])
    t['title'], t['meta'] = body_fix.TITLE[code], body_fix.META[code]
    t['lead'], t['print'] = f(t['lead']), f(t['print'])
    t['glance'] = [f(g) for g in t['glance']]
    t['qa'] = [(f(q), f(a)) for q, a in t['qa']]
    t['faq'] = [(f(q), f(a)) for q, a in t['faq']]
    return t


def render(lc):
    code, hreflang, htmllang, locale, cc, hl, name = lc
    t = web_copy(code)
    copy = store_copy(locale)
    _, secs, closing = sections(copy['description'])
    secs = [(body_fix.fix(code, h), [body_fix.fix(code, i) for i in items]) for h, items in secs]
    closing = body_fix.fix(code, closing)
    lead = t['lead']  # 첫 화면 소개는 스토어 첫 문단 대신 first_l10n(AI 분석 먼저)
    alts = '\n'.join('<link rel="alternate" hreflang="%s" href="%s">' % (x[1], url(x[0])) for x in LANGS)
    alts += '\n<link rel="alternate" hreflang="x-default" href="%s">' % BASE
    nav = ' '.join(('<b>%s</b>' % esc(x[6])) if x[0] == code else
                   '<a href="%s" hreflang="%s" lang="%s">%s</a>' % (page_name(x[0]), x[1], x[2], esc(x[6]))
                   for x in LANGS)
    ios = 'https://apps.apple.com/%s/app/id%s' % (cc, ASC_ID)
    play = 'https://play.google.com/store/apps/details?id=%s&hl=%s' % (PKG, hl)
    stores = ('<div class="stores"><a href="%s">%s</a><a class="play" href="%s">%s</a></div>'
              % (esc(ios), esc(t['ios']), esc(play), esc(t['play'])))
    out = []
    out.append('<!doctype html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">' % htmllang)
    out.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    out.append('<title>%s</title>' % esc(t['title']))
    out.append('<meta name="description" content="%s">' % esc(t['meta']))
    out.append('<link rel="canonical" href="%s">' % url(code))
    out.append(alts)
    out.append('<meta property="og:type" content="website">\n<meta property="og:site_name" content="RallyStat">')
    out.append('<meta property="og:title" content="%s">' % esc(t['title']))
    out.append('<meta property="og:description" content="%s">' % esc(t['meta']))
    out.append('<meta property="og:url" content="%s">' % url(code))
    out.append(share_tags(code, copy['title']))
    out.append('<meta name="color-scheme" content="light dark">')
    out.append('<style>%s</style>' % CSS.strip())
    out.append(jsonld(code, t, copy, lead))
    out.append('</head>\n<body>\n<main>')
    out.append('<nav class="langs" aria-label="%s">%s</nav>' % (esc(t['langs']), nav))
    out.append('<h1>%s</h1>' % esc(copy['title']))
    out.append(updated_line(code))
    out.append('<p class="lead">%s</p>' % esc(lead))
    out.append(stores)
    out.append(shots_html(code))
    out.append('<section class="glance"><h2>%s</h2><ul>%s</ul></section>'
               % (esc(t['glance_h']), ''.join('<li>%s</li>' % esc(g) for g in t['glance'])))
    for i, (q, a) in enumerate(t['qa']):
        out.append('<h2>%s</h2>\n<p>%s</p>' % (esc(q), esc(a)))
        if i == 0:  # '최고의 앱?' 답 바로 뒤에 비교 페이지
            out.append('<p><a href="%s">%s →</a></p>' % (cmp_name(code), esc(t['compare'])))
    out.append('<h2>%s</h2>' % esc(t['features_h']))
    for h, items in secs:
        out.append('<h3>%s</h3>\n<ul>%s</ul>' % (esc(h), ''.join('<li>%s</li>' % esc(i) for i in items)))
    out.append('<h2>%s</h2>\n<dl class="faq">%s</dl>'
               % (esc(t['faq_h']), ''.join('<dt>%s</dt><dd>%s</dd>' % (esc(q), esc(a)) for q, a in t['faq'])))
    out.append('<p><a href="%s">%s →</a></p>' % (PRINT_URL, esc(t['print'])))
    out.append('<p>%s</p>' % esc(closing))
    out.append(stores)
    out.append('<footer><a href="%s">%s</a> · <a href="support.html">%s</a> · <a href="privacy.html">%s</a> · %s · '
               '<a href="mailto:syninasoft@gmail.com">syninasoft@gmail.com</a></footer>'
               % (cmp_name(code), esc(t['compare']), esc(t['support']), esc(t['privacy']), esc(t['by'])))
    out.append('</main>\n</body>\n</html>\n')
    return '\n'.join(out)


CMP_CSS = """
.tw{overflow-x:auto;margin:16px 0;border:1px solid var(--line);border-radius:12px;background:var(--card)}
table{border-collapse:collapse;width:100%;min-width:620px;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}
thead th{font-size:13px;color:var(--soft)}
tbody tr:last-child th,tbody tr:last-child td{border-bottom:0}
.note{font-size:14px;color:var(--soft);margin-top:28px}
"""


def render_compare(lc):
    """공정 비교 페이지. 사실은 compare_l10n.APPS(스토어 확인값), 문장은 compare_l10n.C."""
    code, hreflang, htmllang, locale, cc, hl, name = lc
    c, t = C[code], L[code]
    fill = lambda x: x.format(**c['tok'])
    alts = '\n'.join('<link rel="alternate" hreflang="%s" href="%s">' % (x[1], cmp_url(x[0])) for x in LANGS)
    alts += '\n<link rel="alternate" hreflang="x-default" href="%s">' % cmp_url('en')
    nav = ' '.join(('<b>%s</b>' % esc(x[6])) if x[0] == code else
                   '<a href="%s" hreflang="%s" lang="%s">%s</a>' % (cmp_name(x[0]), x[1], x[2], esc(x[6]))
                   for x in LANGS)

    def table(keys):
        rows = []
        for k in keys:
            a = APPS[k]
            nm = esc(a['name'])
            if k == 'rallystat':
                nm = '<a href="%s">%s</a>' % (page_name(code), nm)
            rows.append('<tr><th scope="row">%s</th><td>%s</td><td>%s</td><td>%s</td></tr>'
                        % (nm, esc(c['best'][k]), esc(fill(a['plat'])), esc(fill(a['price']))))
        head = ''.join('<th scope="col">%s</th>' % esc(h) for h in c['th'])
        return '<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, ''.join(rows))

    keys = GLOBAL + LOCAL.get(code, [])
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': c['h1'], 'inLanguage': htmllang,
          'itemListElement': [{'@type': 'ListItem', 'position': i + 1,
                               'item': {'@type': 'SoftwareApplication', 'name': APPS[k]['name'],
                                        'applicationCategory': 'SportsApplication',
                                        'operatingSystem': fill(APPS[k]['plat']),
                                        'description': c['best'][k], 'url': APPS[k]['src'][0]}}
                              for i, k in enumerate(keys)]}
    out = ['<!doctype html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">' % htmllang,
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<title>%s</title>' % esc(c['title']),
           '<meta name="description" content="%s">' % esc(c['meta']),
           '<link rel="canonical" href="%s">' % cmp_url(code), alts,
           '<meta property="og:type" content="article">',
           '<meta property="og:site_name" content="RallyStat">',
           '<meta property="og:url" content="%s">' % cmp_url(code),
           '<meta property="og:title" content="%s">' % esc(c['title']),
           '<meta property="og:description" content="%s">' % esc(c['meta']),
           share_tags(code, store_copy(locale)['title']),
           '<meta name="color-scheme" content="light dark">',
           '<style>%s%s</style>' % (CSS.strip(), CMP_CSS),
           '<script type="application/ld+json">\n%s\n</script>'
           % json.dumps(ld, ensure_ascii=False, indent=1).replace('</', '<\\/'),
           '</head>\n<body>\n<main>',
           '<nav class="langs" aria-label="%s">%s</nav>' % (esc(t['langs']), nav),
           '<h1>%s</h1>' % esc(c['h1']),
           '<p class="lead">%s</p>' % esc(c['intro']),
           table(GLOBAL)]
    if LOCAL.get(code):
        out += ['<h2>%s</h2>' % esc(c['local_h']), table(LOCAL[code])]
    out += ['<h2>%s</h2>' % esc(c['fit_h']), '<p>%s</p>' % esc(c['fit']),
            '<h2>%s</h2>' % esc(c['choose_h']),
            '<ul>%s</ul>' % ''.join('<li>%s</li>' % esc(x) for x in c['choose']),
            '<p class="note">%s</p>' % esc(c['note']),
            '<footer><a href="%s">%s</a> · <a href="support.html">%s</a> · <a href="privacy.html">%s</a> · %s</footer>'
            % (page_name(code), esc(c['back']), esc(t['support']), esc(t['privacy']), esc(t['by'])),
            '</main>\n</body>\n</html>\n']
    return '\n'.join(out)


def sitemap():
    alts = ''.join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (x[1], url(x[0])) for x in LANGS)
    alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % BASE
    urls = ''.join('\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>%s\n  </url>' % (url(x[0]), TODAY, alts)
                   for x in LANGS)
    calts = ''.join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (x[1], cmp_url(x[0])) for x in LANGS)
    urls += ''.join('\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>%s\n  </url>' % (cmp_url(x[0]), CMP_DATE, calts)
                    for x in LANGS)
    for extra in ('support.html', 'privacy.html', 'delete-account.html'):
        urls += '\n  <url>\n    <loc>%s%s</loc>\n  </url>' % (BASE, extra)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            '%s\n</urlset>\n' % urls)


def main():
    assert set(L) == {x[0] for x in LANGS} == set(C)
    for lc in LANGS:
        io.open(os.path.join(ROOT, page_name(lc[0])), 'w', encoding='utf-8', newline='\n').write(render(lc))
        io.open(os.path.join(ROOT, cmp_name(lc[0])), 'w', encoding='utf-8', newline='\n').write(render_compare(lc))
    io.open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(sitemap())
    io.open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(
        'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % BASE)
    body_fix.check()
    print('ok', len(LANGS), 'pages')


if __name__ == '__main__':
    main()
