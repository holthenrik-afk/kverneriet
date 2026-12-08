#!/usr/bin/env python3
"""Restaurantsidene (/majorstua/, /solli/, /tonsberg/) fra én mal + content/venues.json + content/menus.js.
Hver side har: hero med navn og sted, om-tekst, galleri, presse (media.py), booking (Zenchef + gruppeforespørsel),
praktisk info (åpningstider, adresse, kontakt, PDF-menyer), take-away-kanaler og FAQ – alt fra samme datakilde
som JSON-LD-en, så tekst og strukturerte data aldri spriker. Kjør: python3 tools/build.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv, chrome, modal, media as MD, faq, i18n_gen as G, pages
os.chdir(kv.ROOT)

V = kv.venues(); ORG = V['org']
e = kv.esc

def pdf_lenke(url, cls, i18n, tekst, spor=''):
    """Knapp til en PDF fra Sanity (Restauranter → Drikkemeny og barnemeny). Tom streng når PDF-en mangler,
    så en restaurant uten PDF ikke får en død knapp."""
    if not url: return ''
    spor = f' data-track="{spor}"' if spor else ''
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener"{spor} data-i18n="{i18n}">{tekst}</a>'

def pdf_blokk(v):
    """«Menyer i PDF» i kontaktkortet. Forsvinner helt når restauranten verken har drikke- eller barnemeny."""
    knapper = [k for k in (pdf_lenke(v['menuPdf'].get('drinks'), 'btn btn--ghost btn--sm btn--block', 'practical.drinks', 'Drikkemeny (PDF)'),
                           pdf_lenke(v['menuPdf'].get('kids'), 'btn btn--ghost btn--sm btn--block', 'practical.kids', 'Barnemeny (PDF)')) if k]
    if not knapper: return ''
    linjer = ''.join(f'          {k}\n' for k in knapper)
    return ('        <h3 class="display-4" style="margin-top:var(--space-5)" data-i18n="practical.pdfs">Menyer i PDF</h3>\n'
            f'        <div class="stack-2" style="margin-top:var(--space-3)">\n{linjer}        </div>\n')

# Om-tekster, bilder og slagord per restaurant ligger i content/venues.json under «copy» (redigeres i Sanity).
def copy_of(v):
    c = v['copy']
    sl = c['slogan'] if isinstance(c['slogan'], dict) else {'no': c['slogan'], 'en': c['slogan']}
    return dict(heroSub=(c['heroSub']['no'], c['heroSub'].get('en') or c['heroSub']['no']), slogan=(sl['no'], sl.get('en') or sl['no']), heroAlt=c['heroImg']['alt'], heroImg=c['heroImg']['url'],
                about=[(c['about1']['no'], c['about1'].get('en') or c['about1']['no']), (c['about2']['no'], c['about2'].get('en') or c['about2']['no'])],
                aboutImg=(c['aboutImg']['url'], c['aboutImg']['alt']), gallery=[(g['url'], g['alt'], '1/1') for g in c['gallery']])

def day_label(days):
    key = 'd.' + '-'.join(d[:3].lower() for d in days)
    no = kv.day_range(days, 'no'); en = kv.day_range(days, 'en')
    return G.add(key, no[0].upper() + no[1:] + ':', en + ':'), no[0].upper() + no[1:] + ':'

def hours_block(v):
    lunch_en = faq.LUNCH_EN[v['slug']]
    G.add(f'{v["slug"]}.lunch', f'Lunsj serveres {v["lunch"]}. Hele menyen fra åpning.', f'Lunch is served {lunch_en}. Full menu from opening.')
    return f'''        <div class="stack-6" style="margin-top:var(--space-5)">
          {chrome.hours_table(v)}
          <p class="caption" data-i18n="{v['slug']}.lunch">Lunsj serveres {e(v['lunch'])}. Hele menyen fra åpning.</p>
          <p>{chrome.hours_link()}</p>
        </div>'''

# Baren, sted for sted. Bildene er rombilder, ikke produktbilder: alkoholloven §9-2
# forbyr reklame for alkohol, og Tønsberg har fått advarsel før. Teksten handler om
# rommet og åpningstiden, og det eneste vi nevner i glasset er det alkoholfrie.
BAR = {
    'majorstua': dict(
        img='/assets/img/bar-majorstua.jpg',
        alt=('Den blå baren på Kverneriet Majorstua, med barkrakker og grønne fløyelsbenker',
             'The blue bar at Kverneriet Majorstua, with bar stools and green velvet benches'),
        h2=('Baren på Majorstua', 'The bar at Majorstua'),
        p1=('Baren ligger innerst i lokalet, bak de grønne fløyelsbenkene: blått panel, marmorplate '
            'og noen få krakker. Det er like mye et sted å vente på bordet som et sted å bli sittende etter maten.',
            'The bar sits at the far end of the room, behind the green velvet benches: blue panelling, a marble '
            'top and a handful of stools. It works just as well for waiting for your table as for staying on after dinner.')),
    'solli': dict(
        img='/assets/img/bar-solli.jpg',
        alt=('Bartender bak marmorbaren på Kverneriet Solli, med Solli plass utenfor vinduet',
             'A bartender behind the marble bar at Kverneriet Solli, with Solli plass outside the window'),
        h2=('Baren på Solli', 'The bar at Solli'),
        p1=('Baren på Solli går langs vinduet ut mot plassen, med marmorplate og utsikt til trafikken. '
            'Her er det like greit å sette seg alene med telefonen som å vente på resten av gjengen.',
            'The bar at Solli runs along the window facing the square, with a marble top and a view of the traffic. '
            'Just as good for sitting down alone with your phone as for waiting for the rest of your party.')),
    'tonsberg': dict(
        img='/assets/img/bar-tonsberg.jpg',
        alt=('Bartender bak baren på Kverneriet Tønsberg, under lyslenkene',
             'A bartender behind the bar at Kverneriet Tønsberg, under the string lights'),
        h2=('Baren i Tønsberg', 'The bar in Tønsberg'),
        p1=('Baren ligger rett innenfor terrassen mot kanalen. Om sommeren går det meste ut på brygga, '
            'om vinteren blir folk sittende her inne under lyslenkene.',
            'The bar is just inside the terrace facing the canal. In summer most of it moves out onto the quay; '
            'in winter people stay inside under the string lights.')),
}


# Bakgrunnsvideo i toppen, der det finnes. Filene ligger i assets/video (se chrome.bg_video).
# Tønsberg har ingen ennå og beholder bildet alene.
VIDEO = {'majorstua': 'majorstua', 'solli': 'solli'}


def bar_hours(v):
    """Åpningstidene for baren, som én linje. Samme kilde som praktisk-seksjonen."""
    no = ', '.join(f'{kv.day_range(h["days"])} til {kv.hhmm(h["closes"])}' for h in v['hours']['bar'])
    en = ', '.join(f'{kv.day_range(h["days"], "en")} until {kv.hhmm(h["closes"])}' for h in v['hours']['bar'])
    return no, en


def bar_section(v):
    s = v['slug']; b = BAR[s]
    G.add('v.barEyebrow', 'Baren', 'The bar')
    G.add(f'{s}.barH2', *b['h2'])
    G.add(f'{s}.bar1', *b['p1'])
    # Klokkeslettene står i åpningstidene lenger ned på siden, ikke i teksten (Viktor 05.11.2026)
    G.add(f'{s}.bar2', 'Du trenger ikke spise for å sitte her. Baren holder åpent etter at kjøkkenet stenger, og vi har et stort '
                       'alkoholfritt utvalg, så det finnes alltid noe ordentlig i glasset.',
          'You do not have to eat to sit here. The bar stays open after the kitchen closes, and we keep a large alcohol-free selection, '
          'so there is always something proper in the glass.')
    G.add('v.barCta', 'Mer om baren', 'More about the bar')
    return f"""  <!-- Baren -->
  <section class="section section--flush-top" id="bar">
    <div class="wrap grid-2 grid-2--start">
      <figure class="photo" style="aspect-ratio:4/3"><img data-bilde="bar.{s}" src="{b['img']}" alt="{e(b['alt'][0])}" loading="lazy"></figure>
      <div>
        <header class="sec-head">
          <div class="sec-head__rule"></div>
          <span class="kv-eyebrow" data-i18n="v.barEyebrow">Baren</span>
          <h2 class="display-3" data-i18n="{s}.barH2">{e(b['h2'][0])}</h2>
        </header>
        <p class="lede" style="margin-top:var(--space-5)" data-i18n="{s}.bar1">{e(b['p1'][0])}</p>
        <p style="margin-top:var(--space-4)" data-i18n="{s}.bar2">{e(G._D['no'][f'{s}.bar2'])}</p>
        <div class="cta-row" style="margin-top:var(--space-6)">
          {pdf_lenke(v['menuPdf'].get('drinks'), 'btn btn--outline btn--md', 'practical.drinks', 'Drikkemeny (PDF)', f'pdf:drikke:bar:{s}')}
          <a class="btn btn--ghost btn--md" href="/cocktails/" data-i18n="v.barCta">Mer om baren</a>
          <a class="btn btn--ghost btn--md" href="/late-night/" data-i18n="lp.late">Late night</a>
        </div>
      </div>
    </div>
  </section>

"""


def page(v):
    s = v['slug']; c = copy_of(v); a = v['address']; p = pages.PAGES[s]
    KV = lambda felt: kv.kilde(f'venue-{s}', 'venue', felt)  # klikk-for-å-redigere i Studio
    G.add(f'{s}.heroSub', *c['heroSub']); G.add(f'{s}.slogan', *c['slogan'])
    for i, (no, en) in enumerate(c['about']): G.add(f'{s}.about{i+1}', no, en)
    G.add('v.welcome', 'Velkommen til', 'Welcome to'); G.add('v.faq', 'Spørsmål', 'FAQ'); G.add('v.takeaway', 'Take-away', 'Take-away')
    G.add('book.venueIntro', 'Book online for inntil {n} personer og få bekreftelse med en gang. Større grupper sender forespørsel her – vi svarer på e-post. Vi har også mange drop-in-bord.',
          'Book online for up to {n} guests with instant confirmation. Larger groups send a request here – we reply by e-mail. We also keep plenty of walk-in tables.')
    G.add('practical.pdfs', 'Menyer i PDF', 'PDF menus'); G.add('practical.drinks', 'Drikkemeny (PDF)', 'Drinks menu (PDF)'); G.add('practical.kids', 'Barnemeny (PDF)', 'Kids menu (PDF)')
    G.add('contact.emailNote', 'Spørsmål og henvendelser (booking gjøres online)', 'Questions and enquiries (bookings are made online)')
    media_items = [m for m in MD.MEDIA if m['venue'] in (s, 'generelt')]
    gallery = ''.join(f'        <figure class="photo" style="aspect-ratio:{r}"><img src="{src}" alt="{e(alt)}" loading="lazy"></figure>\n' for src, alt, r in c['gallery'])
    book_intro = G._D['no']['book.venueIntro'].replace('{n}', str(v['groupThreshold']))
    facebook = f'          <a class="btn btn--ghost btn--sm btn--block" href="{v["facebook"]}" target="_blank" rel="noopener">Facebook{(" – " + e(v["fullName"])) if v["facebook"] not in ORG["sameAs"][:1] else ""}</a>\n' if v.get('facebook') else ''
    since_key = G.add(f'{s}.since', f'{e(v["area"])}, {e(v["city"])} · siden {v["since"]}', f'{faq.AREA_EN[s]}, {e(v["city"])} · since {v["since"]}')
    hero_video, hero_knapp = chrome.bg_video(VIDEO[s]) if s in VIDEO else ('', '')
    html = f'''<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])}</title>
<meta name="description" content="{e(p['desc'])}">
<!-- seo:start -->
<!-- seo:end -->
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/site.css">
<script src="/content/i18n.js" defer></script>
<script src="/content/i18n-gen.js" defer></script>
<script src="/site.js" defer></script>
</head>
<body data-venue="{s}">

{chrome.header(active=s, menu_href=kv.url(s + '-menu'))}
<!-- Undermeny for restauranten -->
{chrome.venue_nav(s)}

<main id="main">

  <!-- Hero — den ene mørke seksjonen på siden -->
  <section class="hero-dark hero-dark--venue">
    <img class="hero-dark__img"{KV('heroImage')} src="{c['heroImg']}" alt="{e(c['heroAlt'])}" fetchpriority="high" decoding="async">{hero_video}<div class="hero-dark__scrim" aria-hidden="true"></div>
    <div class="hero-dark__content">
      <span class="kv-eyebrow" data-i18n="{since_key}">{e(v['area'])}, {e(v['city'])} · siden {v['since']}</span>
      <h1 class="hero-title" style="margin-top:var(--space-3);max-width:14ch"{KV('fullName')}>{e(v['fullName'])}</h1>
      <p class="hero-sub" data-i18n="{s}.heroSub"{KV('heroSub')}>{e(c['heroSub'][0])}</p>
      <p class="kv-eyebrow hero-slogan" data-i18n="{s}.slogan"{KV('slogan')}>{e(c['slogan'][0])}</p>
      <div class="hero-ctas" style="display:flex;gap:12px;margin-top:var(--space-6);flex-wrap:wrap">
        <a class="btn btn--primary btn--lg" href="#booking" data-book-open data-book-venue="{s}" data-track="cta:book:{s}" data-i18n="act.book">Book bord</a>
        <a class="btn btn--paper btn--lg" href="{kv.url(s + '-menu')}" data-i18n="act.seeMenu">Se menyen</a>
        <button class="btn btn--ghost btn--lg" type="button" data-order-open data-track="cta:takeaway:{s}" data-i18n="act.order">Bestill take-away</button>
      </div>
    </div>
    {hero_knapp}
  </section>

  <!-- Om -->
  <section class="section" id="about">
    <div class="wrap grid-2">
      <div>
        <header class="sec-head">
          <div class="sec-head__rule"></div>
          <span class="kv-eyebrow" data-i18n="v.welcome">Velkommen til</span>
          <h2 class="display-2">{e(v['fullName'])}{(', ' + e(v['city'])) if v['city'] != v['name'] else ''}</h2>
        </header>
        <p class="lede" style="margin-top:var(--space-5)" data-i18n="{s}.about1"{KV('about1')}>{e(c['about'][0][0])}</p>
        <p style="margin-top:var(--space-4)" data-i18n="{s}.about2"{KV('about2')}>{e(c['about'][1][0])}</p>
        <div class="cta-row" style="margin-top:var(--space-6)">
          <a class="btn btn--outline btn--md" href="{kv.url(s + '-menu')}" data-i18n="v.menuCta">Se hele menyen</a>
          {pdf_lenke(v['menuPdf'].get('drinks'), 'btn btn--outline btn--md', 'practical.drinks', 'Drikkemeny (PDF)', f'pdf:drikke:{s}')}
          <a class="btn btn--ghost btn--md" href="/lunsj/" data-i18n="lp.lunch">Lunsj</a>
          <a class="btn btn--ghost btn--md" href="/selskap/" data-i18n="lp.groups">Selskap og grupper</a>
        </div>
      </div>
      <figure class="photo" style="aspect-ratio:4/3"><img{KV('aboutImage')} src="{c['aboutImg'][0]}" alt="{e(c['aboutImg'][1])}" loading="lazy"></figure>
    </div>
  </section>

{bar_section(v)}  <!-- Galleri -->
  <section class="section section--flush-top" id="gallery">
    <div class="wrap">
      <div class="divider"><span data-i18n="v.gallery">Galleri</span></div>
      <div class="gallery-grid" style="margin-top:var(--space-5)"{KV('gallery')}>
{gallery}      </div>
    </div>
  </section>

{MD.section(media_items)}
  <!-- Booking -->
  <section class="section section--tint" id="booking">
    <div class="wrap booking-grid">
      <div>
        <header class="sec-head">
          <div class="sec-head__rule"></div>
          <span class="kv-eyebrow" data-i18n="book.eyebrow">Bord til to?</span>
          <h2 class="display-3" data-i18n="book.title">Book bord</h2>
        </header>
        <p class="lede" style="margin-top:var(--space-5)" data-i18n="book.venueIntro" data-i18n-n="{v['groupThreshold']}">{e(book_intro)}</p>
        <p class="caption" style="margin-top:var(--space-4)"><a href="{modal.zenchef_url(s)}" target="_blank" rel="noopener" data-i18n="book.openWindow">Åpne online booking i eget vindu</a></p>
      </div>
      <div class="card card--pad-lg">
        {modal.booking_form('p', False, venue=s)}
      </div>
    </div>
  </section>

  <!-- Praktisk -->
  <section class="section" id="practical">
    <div class="wrap practical-grid">
      <div>
        <header class="sec-head">
          <div class="sec-head__rule"></div>
          <h2 class="display-3" data-i18n="hours.title">Åpningstider</h2>
        </header>
{hours_block(v)}
      </div>

      <div class="card">
        <h3 class="display-4" data-i18n="addr.title">Adresse</h3>
        <div class="kv-eyebrow" style="margin-top:var(--space-4)">{e(v['fullName'])}</div>
        <p style="margin-top:var(--space-2)">{e(a['street'])}<br>{a['postalCode']} {e(a['city'])}</p>
        <div class="stack-2" style="margin-top:var(--space-5)">
          <a class="btn btn--outline btn--sm btn--block" href="{v['maps']['google']}" target="_blank" rel="noopener"><span class="btn__glyph" aria-hidden="true">➼</span> Google Maps</a>
          <a class="btn btn--outline btn--sm btn--block" href="{v['maps']['apple']}" target="_blank" rel="noopener"><span class="btn__glyph" aria-hidden="true">➼</span> Apple Maps</a>
        </div>
      </div>

      <div class="card">
        <h3 class="display-4" data-i18n="contact.title">Kontakt</h3>
        <div class="stack-2" style="margin-top:var(--space-4)">
          <a class="btn btn--ghost btn--sm btn--block" href="tel:{ORG['telephone']}">{ORG['telephoneDisplay']}</a>
          <a class="btn btn--ghost btn--sm btn--block" href="mailto:{v['email']}">{v['email']}</a>
          <p class="caption" data-i18n="contact.emailNote">Spørsmål og henvendelser (booking gjøres online)</p>
{facebook}        </div>
{pdf_blokk(v)}      </div>
    </div>
  </section>

  <!-- Take-away -->
  <section class="section section--tint" id="order">
    <div class="wrap grid-2 grid-2--start">
      <div>
        <header class="sec-head">
          <div class="sec-head__rule"></div>
          <span class="kv-eyebrow" data-i18n="ta.eyebrow">Ta Kverneriet med hjem</span>
          <h2 class="display-3" data-i18n="v.orderTitle">Bestill take-away</h2>
        </header>
        <p class="lede" style="margin-top:var(--space-5)" data-i18n="home.taBody">Vi tar take-away like seriøst som maten vi serverer i restauranten. Er det Norges beste take-away-burger? Noen mener det - vi lar deg avgjøre.</p>
        <p style="margin-top:var(--space-4)"><a href="/takeaway/" data-i18n="ta.more">Les mer om take-away og emballasjen vår</a></p>
      </div>
      <div class="card">
        {modal.order_group(s)}
        <div style="margin-top:var(--space-4)">{modal.delivery_note(s)}</div>
      </div>
    </div>
  </section>

{faq.section(faq.venue_faq(v))}
</main>

{chrome.footer(menu_href=kv.url(s + '-menu'))}
{modal.MODAL}
</body>
</html>
'''
    G.add('ta.more', 'Les mer om take-away og emballasjen vår', 'More about take-away and our packaging')
    return html

def build():
    for v in V['venues']:
        kv.write(v['slug'], page(v)); print(kv.path(v['slug']), 'ok')

if __name__ == '__main__':
    build(); G.write()
