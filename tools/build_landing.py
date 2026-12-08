#!/usr/bin/env python3
"""Landingssidene (/lunsj/, /julebord/, /selskap/, /late-night/) fra én mal. Header/footer fra chrome.py,
modal fra modal.py, mediekort fra media.py, FAQ fra faq.py, titler fra pages.py. Fakta (åpningstider,
pakker, priser) hentes fra content/venues.json så sidene aldri lover noe restaurantene ikke har.
Kjør: python3 tools/build.py"""
import os, sys, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv, chrome, modal, media as MD, faq, pages, i18n_gen as G
os.chdir(kv.ROOT)

V = kv.venues(); ORG = V['org']; PK = ORG['packages']
e = kv.esc
def vv(slug): return kv.venue(slug)

def bar_cards():
    """Ett kort per restaurant på /cocktails/. Tekst, bilder og åpningstider hentes fra
    build_venue.BAR, så barseksjonen på restaurantsiden og kortet her aldri spriker."""
    import build_venue as BV
    G.add('lp.barsEyebrow', 'Baren, sted for sted', 'The bar, place by place')
    G.add('lp.barCta', 'Se restauranten', 'See the restaurant')
    cells = ''
    for v in V['venues']:
        s = v['slug']; b = BV.BAR[s]; hn, he = BV.bar_hours(v)
        G.add(f'{s}.barH2', *b['h2']); G.add(f'{s}.bar1', *b['p1'])
        G.add(f'{s}.barHours', f'Åpent {hn}', f'Open {he}')
        cells += (f'        <article class="bar-kort">\n'
                  f'          <figure class="photo" style="aspect-ratio:4/3"><img data-bilde="bar.{s}" src="{b["img"]}" alt="{e(b["alt"][0])}" loading="lazy"></figure>\n'
                  f'          <h3 class="display-4" style="margin-top:var(--space-4)" data-i18n="{s}.barH2">{e(b["h2"][0])}</h3>\n'
                  f'          <p style="margin-top:var(--space-3)" data-i18n="{s}.bar1">{e(b["p1"][0])}</p>\n'
                  f'          <p class="caption" style="margin-top:var(--space-3)" data-i18n="{s}.barHours">Åpent {e(hn)}</p>\n'
                  f'          <a class="btn btn--outline btn--sm" href="{kv.url(s)}#bar" data-i18n="lp.barCta">Se restauranten</a>\n'
                  f'        </article>\n')
    return f"""
  <section class="section section--flush-top" id="barene">
    <div class="wrap">
      <div class="divider"><span data-i18n="lp.barsEyebrow">Baren, sted for sted</span></div>
      <div class="grid-3" style="margin-top:var(--space-6)">
{cells}      </div>
    </div>
  </section>
"""


def hours_section():
    """Åpningstidene for alle tre stedene, på sidene der tid er det gjesten lurer på
    ("hours": true i landing.json). Samme tabell som på restaurantsidene."""
    G.add('lp.hoursEyebrow', 'Åpningstider', 'Opening hours')
    cells = ''.join(
        f'        <div>\n          <h3 class="display-4"><a href="{kv.url(v["slug"])}">{e(v["fullName"])}</a></h3>\n'
        f'          <div style="margin-top:var(--space-3)">{chrome.hours_table(v)}</div>\n        </div>\n'
        for v in V['venues'])
    return f"""
  <section class="section section--flush-top" id="apningstider">
    <div class="wrap">
      <div class="divider"><span data-i18n="lp.hoursEyebrow">Åpningstider</span></div>
      <div class="grid-3" style="margin-top:var(--space-6)">
{cells}      </div>
      <p style="margin-top:var(--space-5);text-align:center">{chrome.hours_link()}</p>
    </div>
  </section>"""


def julebord_film(knapper):
    """Julebordfilmen (Henrik 01.12.2026), stående 9:16 med tekst brent inn. Den spiller uten lyd når den er synlig,
    og gjesten kan slå på lyden. Kuttet etter innholdet: originalen har 34 sekunder svart på slutten."""
    G.add('jul.film.eyebrow', 'Julebord hos Kverneriet', 'Christmas parties at Kverneriet')
    G.add('jul.film.label', 'Film om julebord hos Kverneriet', 'Film about Christmas parties at Kverneriet')
    return f"""
  <section class="section section--flush-top" id="film">
    <div class="wrap">
      <header class="sec-head sec-head--center"><div class="sec-head__rule"></div><span class="kv-eyebrow" data-i18n="jul.film.eyebrow">Julebord hos Kverneriet</span></header>
      <figure class="lp-film">
        <video class="lp-film__video" controls playsinline muted loop preload="none" poster="/assets/video/julebord-plakat.jpg" width="720" height="1280" data-lp-film data-i18n-label="jul.film.label" aria-label="Film om julebord hos Kverneriet"><source src="/assets/video/julebord.mp4" type="video/mp4"></video>
      </figure>
      <div class="lp-film__knapper">
        {knapper}
      </div>
    </div>
  </section>"""


def julebord_rom():
    """Private rom på /julebord/: én rad per restaurant, under hverandre (Henrik 01.12.2026). Innholdet er det samme
    som på /private-rom/ (dokumentet «Private rom (Chambre Séparée)» i Sanity). Mangler et rom tekst, står en kort
    standardtekst, og mangler det bilde, står teksten alene. Knappen åpner skjemaet for større grupper på den restauranten."""
    d = kv.load_json('private-rooms.json', {}) or {}
    rom = [r for r in d.get('rooms') or [] if r.get('restaurant') in kv.VENUE_SLUGS and (r.get('title') or {}).get('no')]
    if not rom: return ''
    navn = {v['slug']: v for v in V['venues']}
    tittel = (d.get('title') or {}) if (d.get('title') or {}).get('no') else {'no': 'Chambre Séparée', 'en': 'Chambre Séparée'}
    intro = d.get('intro') or {}
    G.add('jul.rom.eyebrow', 'Private rom', 'Private rooms')
    G.add('jul.rom.title', tittel['no'], tittel.get('en') or tittel['no'])
    G.add('rom.cta', 'Send forespørsel om rommet', 'Send booking request')
    ingress = ''
    if intro.get('no'):
        G.add('jul.rom.intro', intro['no'], intro.get('en') or intro['no'])
        ingress = f'\n      <p class="lede" style="margin-top:var(--space-4);max-width:62ch" data-i18n="jul.rom.intro">{e(intro["no"])}</p>'
    rader = ''
    for i, r in enumerate(rom):
        s = r['restaurant']; v = navn[s]; f = r.get('photo') or {}
        paa, at = ('i', 'in') if s == 'tonsberg' else ('på', 'at')
        tekst_no = ((r.get('text') or {}).get('no') or '').strip() or f'Et eget rom for julebordet {paa} {v["name"]}. Send en forespørsel, så kommer vi tilbake med forslag til bord og meny.'
        tekst_en = ((r.get('text') or {}).get('en') or '').strip() or (((r.get('text') or {}).get('no') or '').strip()) or f'A private room for your Christmas party {at} {v["name"]}. Send a request and we will come back with a table and menu proposal.'
        G.add(f'julrom.{s}.navn', r['title']['no'], r['title'].get('en') or r['title']['no'])
        G.add(f'julrom.{s}.tekst', tekst_no, tekst_en)
        h = r.get('hotspot') or {}
        pos = f' style="object-position:{round(h["x"] * 100)}% {round(h["y"] * 100)}%"' if isinstance(h.get('x'), (int, float)) and isinstance(h.get('y'), (int, float)) else ''
        bilde = (f'<figure class="photo" style="aspect-ratio:3/2"><img src="{e(f["url"])}" alt="{e(f.get("alt") or r["title"]["no"])}" loading="lazy" decoding="async"{pos}></figure>\n        '
                 if f.get('url') else '')
        rader += f"""
      <div class="rom-rad grid-2{' grid-2--flip' if i % 2 else ''}{'' if bilde else ' rom-rad--tekst'}" id="rom-{s}">
        {bilde}<div>
          <span class="kv-eyebrow">{e(v['fullName'])}</span>
          <h3 class="display-3" style="margin-top:var(--space-2)" data-i18n="julrom.{s}.navn">{e(r['title']['no'])}</h3>
          <p class="rom__tekst" style="margin-top:var(--space-4)" data-i18n="julrom.{s}.tekst">{e(tekst_no)}</p>
          <div style="margin-top:var(--space-5)"><a class="btn btn--primary btn--md" href="{kv.url(s)}#booking" data-book-open data-book-venue="{s}" data-book-mode="large" data-book-occasion="{e('Julebord, ' + r['title']['no'])}" data-track="lp:julebord:rom:{s}" data-i18n="rom.cta">Send forespørsel om rommet</a></div>
        </div>
      </div>"""
    return f"""
  <section class="section section--tint" id="private-rom">
    <div class="wrap">
      <header class="sec-head"><div class="sec-head__rule"></div><span class="kv-eyebrow" data-i18n="jul.rom.eyebrow">Private rom</span><h2 class="display-2" data-i18n="jul.rom.title">{e(tittel['no'])}</h2></header>{ingress}
      <div class="rom-rader">{rader}
      </div>
    </div>
  </section>"""


def page(p):
    slug = p['slug']; meta = pages.PAGES[slug]
    K = lambda felt: kv.kilde(f'landing-{slug}', 'landingPage', felt)  # klikk-for-å-redigere i Studio
    gallery = bar_cards() if p.get('bars') else ''
    if p.get('gallery') and not p.get('bars'):
        cells = ''.join(f'<figure class="photo" style="aspect-ratio:{g[2] if len(g) > 2 else "1/1"}"><img data-bilde="side.{p["slug"]}.galleri.{i}" src="{g[0]}" alt="{e(g[1])}" loading="lazy"></figure>' for i, g in enumerate(p['gallery'], 1))
        gallery = f'''
  <section class="section section--flush-top">
    <div class="wrap"><div class="gallery-grid gallery-grid--lp" style="--kol:{len(p['gallery'])}">{cells}</div></div>
  </section>'''
    # Åpningstidene kommer foran bildene. Galleri-blokken over setter gallery på nytt, så linjen må stå etter den.
    if p.get('hours'): gallery = hours_section() + gallery
    press = ('\n' + MD.section(MD.by_key(*p['media']))) if p.get('media') else ''
    facts = ''.join(
        f'<div class="upgrade-row"{K("facts")}><span class="upgrade-row__glyph" aria-hidden="true">➼</span><span class="upgrade-row__body">'
        f'<span class="upgrade-row__name">{("<a href=\"" + f[2] + "\">" + e(f[0]) + "</a>") if len(f) > 2 and f[2] else e(f[0])}</span><span class="upgrade-row__note">{e(f[1])}</span></span></div>'
        for f in p['facts'])
    others = ''.join(f'<a class="btn btn--outline btn--sm" href="{kv.url(o)}" data-i18n="lp.{k}">{t}</a>' for o, k, t in p['others'])
    venues = ''.join(f'<a class="btn btn--ghost btn--sm" href="{kv.url(v["slug"])}">{e(v["fullName"])}</a>' for v in V['venues'])
    if p['cta'] == 'book':
        cta_primary = f'<a class="btn btn--primary btn--lg" href="/majorstua/#booking" data-book-open data-track="lp:{slug}:book" data-i18n="lp.bookNow">Book bord nå</a>'
    else:
        cta_primary = f'<a class="btn btn--primary btn--lg" href="/majorstua/#booking" data-book-open data-book-mode="large" data-track="lp:{slug}:group" data-i18n="lp.groupCta">Send gruppeforespørsel</a>'
    cta_secondary = (f'<a class="btn btn--ghost btn--md" href="/meny/" data-i18n="act.seeMenu">Se menyen</a>' if p.get('cta2') == 'menu'
                     else f'<a class="btn btn--ghost btn--md" href="/takeaway/" data-order-open data-track="lp:{slug}:takeaway" data-i18n="act.order">Bestill take-away</a>')
    # Julebord: «Se menyen» i toppen går til selskapsmenyene på /packages/ (Henrik 01.12.2026).
    # Julebord: to knapper til samme bookingvindu, begge med julebord fylt ut. 8 eller flere sender gruppeforespørsel,
    # opptil 7 booker bord online. Take-away hører ikke hjemme her (Henrik 01.12.2026).
    if slug == 'julebord':
        G.add('lp.xmasGroup', 'Send gruppeforespørsel (8+)', 'Send a group request (8+)')
        G.add('lp.xmasBook', 'Book bord (opptil 7)', 'Book a table (up to 7)')
        jul = 'href="/majorstua/#booking" data-book-open data-book-occasion="Julebord"'
        cta_primary = (f'<a class="btn btn--primary btn--lg" {jul} data-book-mode="large" data-track="lp:julebord:group" data-i18n="lp.xmasGroup">Send gruppeforespørsel (8+)</a>\n'
                       f'        <a class="btn btn--primary btn--lg" {jul} data-book-mode="online" data-track="lp:julebord:book" data-i18n="lp.xmasBook">Book bord (opptil 7)</a>')
        cta_secondary = ''
    # Selskap og julebord: mange skjønner ikke hva selskapsmenyene er, så siden med pakkene er én knapp unna (Viktor 27.11.2026)
    if slug in ('selskap', 'julebord'):
        G.add('lp.packagesCta', 'Se selskapsmenyene', 'See the set menus')
        cta_secondary += f'{chr(10) + "          " if cta_secondary else ""}<a class="btn btn--outline btn--md" href="/packages/" data-track="lp:{slug}:packages" data-i18n="lp.packagesCta">Se selskapsmenyene</a>'
    # Baren og late night: drikkemenyene er det gjesten leter etter (Viktor 23.11.2026)
    if slug in ('cocktails', 'late-night'):
        G.add('lp.drinksMenus', 'Se drikkemenyene', 'See the drinks menus')
        cta_secondary += f'\n          <a class="btn btn--outline btn--md" href="/meny/#drikkemeny" data-track="lp:{slug}:drikke" data-i18n="lp.drinksMenus">Se drikkemenyene</a>'
    crumbs = f'<nav class="crumbs" aria-label="Brødsmuler"><ol><li><a href="/">Kverneriet</a></li><li><span aria-current="page">{e(p["crumb"])}</span></li></ol></nav>'
    G.add('lp.venues', 'Restaurantene', 'The restaurants')
    return f'''<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(meta['title'])}</title>
<meta name="description" content="{e(meta['desc'])}">
<!-- seo:start -->
<!-- seo:end -->
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/site.css">
<script src="/content/i18n.js" defer></script>
<script src="/content/i18n-gen.js" defer></script>
<script src="/site.js" defer></script>
</head>
<body>

{chrome.header()}
<main id="main">

  <section class="hero-dark hero-dark--short">
    <img class="hero-dark__img" data-bilde="side.{p['slug']}.topp" src="{meta['img']}" alt="{e(p['imgAlt'])}" fetchpriority="high" decoding="async"{(' style="object-position:' + p['pos'] + '"') if p.get('pos') else ''}><div class="hero-dark__scrim" aria-hidden="true"></div>
    <div class="hero-dark__content">
      <span class="kv-eyebrow"{K('eyebrow')}>{e(p['eyebrow'])}</span>
      <h1 class="hero-title" style="margin-top:var(--space-3);max-width:16ch"{K('h1')}>{e(p['h1'])}</h1>
      <p class="hero-sub"{K('sub')}>{e(p['sub'])}</p>
      <div class="hero-ctas" style="display:flex;gap:12px;margin-top:var(--space-6);flex-wrap:wrap">
        {cta_primary}
        <a class="btn btn--paper btn--lg" href="{'/packages/' if slug == 'julebord' else '/meny/'}"{' data-track="lp:julebord:packages"' if slug == 'julebord' else ''} data-i18n="act.seeMenu">Se menyen</a>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      {crumbs}
      <div class="grid-2 grid-2--start">
      <div>
        <header class="sec-head">
          <div class="sec-head__rule"></div>
          <span class="kv-eyebrow"{K('sectionEyebrow')}>{e(p['sec_eyebrow'])}</span>
          <h2 class="display-2"{K('h2')}>{e(p['h2'])}</h2>
        </header>
        {''.join(f'<p class="lede" style="margin-top:var(--space-5)"{K("body")}>{t}</p>' for t in p['body'])}
        <div class="cta-row" style="margin-top:var(--space-6)">
          {cta_primary.replace('btn--lg', 'btn--md')}
          {cta_secondary}
        </div>
      </div>
      <div>
        <div class="card">
          <div class="kv-eyebrow" style="margin-bottom:var(--space-3)"{K('factsTitle')}>{e(p['facts_title'])}</div>
          {facts}
          <p class="caption" style="margin-top:var(--space-4)"{K('factsNote')}>{e(p['facts_note'])}</p>
          <p style="margin-top:var(--space-3)">{chrome.hours_link()}</p>
        </div>
      </div>
      </div>
    </div>
  </section>
{julebord_film(cta_primary.replace('btn--lg', 'btn--md')) + julebord_rom() if slug == 'julebord' else ''}{gallery}{press}
{faq.section(faq.landing_faq(slug))}
  <section class="section section--flush-top">
    <div class="wrap">
      <div class="divider"><span data-i18n="lp.venues">Restaurantene</span></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-top:var(--space-5)">{venues}</div>
      <div class="divider" style="margin-top:var(--space-7)"><span data-i18n="lp.moreEyebrow">Se også</span></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-top:var(--space-5)">{others}</div>
    </div>
  </section>

</main>

{chrome.footer()}
{modal.MODAL}
</body>
</html>
'''

def lunch_sub():
    return ', '.join(f'{vv(s)["lunch"]} på {vv(s)["name"]}' for s in ('majorstua', 'solli')) + f' og {vv("tonsberg")["lunch"]} i Tønsberg'

def tonsberg_unique():
    """Retter som bare finnes på Tønsberg-menyen (fra content/menus.js)."""
    m = kv.menus(); names = {}
    for v in m['venues']: names[v['slug']] = {it['name'] for s in v['menu']['sections'] for it in s['items']}
    uniq = sorted(names['tonsberg'] - names['majorstua'] - names['solli'])
    return ' og '.join([', '.join(uniq[:-1]), uniq[-1]]) if len(uniq) > 1 else (uniq[0] if uniq else 'flere retter')

def hours_line(slug):
    v = vv(slug)
    return ', '.join(f'{kv.day_range(h["days"])} {kv.hhmm(h["opens"])}–{kv.hhmm(h["closes"])}' for h in v['hours']['kitchen'])

# Tekstene ligger i content/landing.json (redigeres i Sanity → tools/fetch_sanity.py). Faktakortene med åpningstider
# regnes fortsatt ut fra venues.json når teksten er tom, så tidene aldri spriker.
def _pages():
    out = []
    for p in kv.landing():
        d = dict(p)
        d['facts'] = [tuple(f) for f in d.get('facts', [])]
        d['others'] = [tuple(o) for o in d.get('others', [])]
        if d.get('gallery'): d['gallery'] = [tuple(g) for g in d['gallery']]
        if isinstance(d.get('body'), list) and d['body'] and isinstance(d['body'][0], dict):
            import portable as PT
            d['body'] = PT.paragraphs(d['body'])
        out.append(d)
    return out
PAGES = _pages()

def build():
    for p in PAGES:
        kv.write(p['slug'], page(p)); print(kv.path(p['slug']), 'ok')

if __name__ == '__main__':
    build(); G.write()
