#!/usr/bin/env python3
"""Bygger hele nettstedet. Rekkefølgen betyr noe:
  1. build_venue / build_menu / build_landing  – genererte sider fra content/*.json|js
  2. index.html og takeaway/index.html         – håndskrevne, får header/footer/modal/FAQ/om-tekst satt inn her
  3. media.py, press.py                         – pressekort og tillitsrad
  4. images.py                                  – responsive bilder (srcset/webp/width/height)
  5. seo_head.py                                – <head>, JSON-LD, sitemap, llms.txt, robots, _redirects, manifest
  6. build_css + cache-busting                  – én CSS-fil, ?v= på CSS/JS
Kjør: python3 tools/build.py"""
import os, re, sys, hashlib, subprocess, datetime, functools
print = functools.partial(print, flush=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv, chrome, modal, faq, carousel, i18n_gen as G, pages, site_images
import build_venue, build_menu, build_landing, build_blog, build_faq, build_info, images, seo_head, dognet, site_texts
import media as MD
os.chdir(kv.ROOT)

V = kv.venues(); ORG = V['org']
e = kv.esc

def cta_section():
    """Heldekkende bånd: «Om Kverneriet – Det startet i Tønsberg».

    Båndet hadde ingen overskrift, bare en ingress og en knapp, så det sa ikke
    hva det handlet om (ønske fra Kverneriet 22.10.2026). Tittelen kommer fra
    aboutTitle i Sanity, og «Les mer» går til /om/.
    """
    sc = kv.site_copy()
    hl = sc.get('heroLede') or {}
    if hl.get('no'): G.add('home.lede', hl['no'], hl.get('en') or hl['no'])
    t = sc.get('aboutTitle') or {'no': 'Det startet i Tønsberg', 'en': 'It started in Tønsberg'}
    G.add('home.aboutEyebrow', 'Om Kverneriet', 'About Kverneriet')
    G.add('home.aboutTitle', t['no'], t.get('en') or t['no'])
    G.add('act.aboutMore', 'Les mer om Kverneriet', 'More about Kverneriet')
    # majorstua-about.jpg kan ikke brukes: den har lesbare Aperol- og Fernet-Branca-plakater
    # på veggen og en hylle med spritflasker. Tønsberg-interiøret er rent, og passer dessuten
    # til «Det startet i Tønsberg».
    G.add('home.ctaAlt', 'Spisesalen på Kverneriet Tønsberg', 'The dining room at Kverneriet Tønsberg')
    return f"""  <section class="cta-band" id="om">
    <img class="cta-band__img" data-bilde="forside.om" src="/assets/img/hero-julebord.jpg" alt="{e(G._D['no']['home.ctaAlt'])}" loading="lazy" decoding="async">
    <div class="cta-band__scrim" aria-hidden="true"></div>
    <div class="cta-band__inner wrap">
      <header class="sec-head sec-head--invert sec-head--center">
        <div class="sec-head__rule"></div>
        <span class="kv-eyebrow" data-i18n="home.aboutEyebrow">Om Kverneriet</span>
        <h2 class="display-2" data-i18n="home.aboutTitle">{e(t['no'])}</h2>
      </header>
      <p class="lede" data-i18n="home.lede">{e(G._D['no']['home.lede'])}</p>
      <div class="band-cta">
        <button class="btn btn--primary btn--lg" type="button" data-book-open data-track="cta:band:book" data-i18n="act.book">Book bord</button>
        <a class="btn btn--paper btn--lg" href="{kv.url('om')}" data-track="cta:band:om" data-i18n="act.aboutMore">Les mer om Kverneriet</a>
      </div>
    </div>
  </section>
"""


def takeaway_section():
    """«Ta Kverneriet med hjem» – take-away hadde ingen plass på forsiden i det hele tatt.

    Egen seksjon, ikke bare et kort i karusellen, fordi det er en egen inntektskanal
    (ønske fra Kverneriet 22.10.2026).
    """
    G.add('home.taEyebrow', 'Take-away på ordentlig', 'Take-away done properly')
    G.add('home.taTitle', 'Ta Kverneriet med hjem', 'Take Kverneriet home')
    G.add('home.taBody',
          'Samme burgere og samme tre dagers fries som i restauranten. Hent selv på '
          'Majorstua, Solli eller i Tønsberg, eller få levert med Wolt og Foodora i Oslo. '
          'Emballasjen har vi designet fra bunnen av, så maten kommer fram slik den '
          'forlot kjøkkenet.',
          'The same burgers and the same three-day fries as in the restaurant. Pick up at '
          'Majorstua, Solli or Tønsberg, or get it delivered with Wolt and Foodora in Oslo. '
          'We designed the packaging from scratch, so the food arrives the way it left the kitchen.')
    # ta-band.jpg er stående 2:3 og blir hardt beskåret i et bredt bånd; hero-takeaway er 16:9.
    G.add('home.taAlt', 'Person med take-away-pose fra Kverneriet på gaten',
          'Someone carrying a Kverneriet take-away bag down the street')
    G.add('act.seeTakeaway', 'Se take-away-menyen', 'See the take-away menu')
    # Tre bilder som krysstoner bak tonelaget. Bare det første har alt-tekst – de to
    # andre er dekorasjon av samme budskap, og tre like alt-tekster ville bare blitt
    # støy i en skjermleser. Krysstoningen står stille for den som har bedt om mindre
    # bevegelse i systemet (prefers-reduced-motion), og da vises det første bildet.
    bilder = [('ta-gate.jpg', G._D['no']['home.taAlt']),
              ('ta-pakking.jpg', ''),
              ('ta-emballasje.jpg', '')]
    lag = '\n    '.join(
        f'<img class="cta-band__img{" cta-band__img--fade" if i else ""}" style="--kv-fade:{i}"'
        f' data-bilde="forside.takeaway.{i + 1}" src="/assets/img/{f}" alt="{e(a)}"{"" if a else " aria-hidden=\"true\""}'
        f' loading="lazy" decoding="async">'
        for i, (f, a) in enumerate(bilder))
    # Videoen legger seg over krysstoningen når den spiller. Bildene står under som
    # reserve, og er det eneste den ser som har slått av bevegelse.
    video, knapp = chrome.bg_video('takeaway')
    return f"""  <section class="cta-band cta-band--skifte">
    {lag}
    {video}
    <div class="cta-band__scrim" aria-hidden="true"></div>
    <div class="cta-band__inner wrap">
      <header class="sec-head sec-head--invert sec-head--center">
        <div class="sec-head__rule"></div>
        <span class="kv-eyebrow" data-i18n="home.taEyebrow">Take-away på ordentlig</span>
        <h2 class="display-2" data-i18n="home.taTitle">Ta Kverneriet med hjem</h2>
      </header>
      <p class="lede" data-i18n="home.taBody">{e(G._D['no']['home.taBody'])}</p>
      <div class="band-cta">
        <button class="btn btn--primary btn--lg" type="button" data-order-open data-track="cta:takeaway:forside" data-i18n="act.order">Bestill take-away</button>
        <a class="btn btn--paper btn--lg" href="{kv.url('takeaway')}" data-track="cta:takeaway:meny" data-i18n="act.seeTakeaway">Se take-away-menyen</a>
      </div>
    </div>
    {knapp}
  </section>
"""


def giftcard_section():
    """Gavekort – den kampanjen som har solgt best, men som ikke sto på forsiden."""
    ORG = kv.venues()['org']
    G.add('home.gcEyebrow', 'Hele året', 'All year round')
    G.add('home.gcTitle', 'Gavekort', 'Gift cards')
    G.add('home.gcBody',
          'Et måltid noen faktisk gleder seg til. Gavekortet gjelder på alle tre '
          'restaurantene, og kommer på e-post med en gang det er kjøpt.',
          'A meal someone actually looks forward to. The gift card works at all three '
          'restaurants and arrives by email as soon as it is bought.')
    # Emballasjebildet lå her før, men det viser take-away – og sto rett under
    # take-away-båndet. Et gavekort selges på måltidet, ikke på esken.
    G.add('home.gcAlt', 'To burgere på tallerken, båret ut i restauranten',
          'Two burgers on plates, carried out into the restaurant')
    G.add('act.buyGiftcard', 'Kjøp gavekort', 'Buy a gift card')
    return f"""  <section class="section section--accent" id="gavekort">
    <div class="wrap">
      <div class="grid-2 grid-2--start sidestilt">
        <figure class="photo sidestilt__bilde" style="aspect-ratio:4/3"><img data-bilde="forside.gavekort" src="/assets/img/g-burger.jpg" alt="{e(G._D['no']['home.gcAlt'])}" loading="lazy" decoding="async"></figure>
        <div>
          <header class="sec-head">
            <div class="sec-head__rule"></div>
            <span class="kv-eyebrow" data-i18n="home.gcEyebrow">Hele året</span>
            <h2 class="display-2" data-i18n="home.gcTitle">Gavekort</h2>
          </header>
          <p class="lede" style="margin-top:var(--space-5)" data-i18n="home.gcBody">{e(G._D['no']['home.gcBody'])}</p>
          <div class="band-cta">
            <a class="btn btn--solid btn--lg" href="{ORG['giftcard']}?utm_source=kverneriet.no&amp;utm_medium=forside&amp;utm_campaign=gavekort" target="_blank" rel="noopener" data-track="cta:gavekort" data-i18n="act.buyGiftcard">Kjøp gavekort</a>
          </div>
        </div>
      </div>
    </div>
  </section>
"""


def locations_section():
    """Restaurantene som egen seksjon igjen (Viktors punkt 6)."""
    G.add('home.locEyebrow', 'Tre steder', 'Three places')
    G.add('home.locTitle', 'Restaurantene', 'The restaurants')
    trio = TRIO_HTML
    for v in kv.venues()['venues']:
        sl = v['copy']['slogan']
        sl = sl if isinstance(sl, dict) else {'no': sl, 'en': sl}
        place = f'{v["address"]["street"]}, {v["city"]} · '
        # Egen i18n-nøkkel per kort, så slagordet bytter språk (adressen gjør den ikke)
        G.add(f'home.card.{v["slug"]}', place + sl['no'].rstrip('.'), place + sl['en'].rstrip('.'))
        line = f'<span data-i18n="home.card.{v["slug"]}">{e(place + sl["no"].rstrip("."))}</span>'
        pat = r'(<a class="venue-panel" href="%s">.*?<span class="kv-eyebrow"><span class="glyph" aria-hidden="true">⋮</span> )(?:<span data-i18n="home\.card\.[a-z]+">[^<]*</span>|[^<]*)(</span>)' % re.escape(kv.url(v['slug']))
        trio, n = re.subn(pat, lambda m: m.group(1) + line + m.group(2), trio, count=1, flags=re.S)
        if n != 1: raise SystemExit(f'venue-panel {v["slug"]}: {n} treff')
    return ('  <section class="section section--flush-top" id="locations">\n    <div class="wrap">\n'
            '      <header class="sec-head"><div class="sec-head__rule"></div>'
            '<span class="kv-eyebrow" data-i18n="home.locEyebrow">Tre steder</span>'
            '<h2 class="display-2" data-i18n="home.locTitle">Restaurantene</h2></header>\n'
            + trio +
            '    </div>\n  </section>\n')


TRIO_HTML = """      <div class="venue-trio" style="margin-top:var(--space-7)">
        <a class="venue-panel" href="/majorstua/">
          <figure class="photo" style="aspect-ratio:3/4"><img data-bilde="forside.sted.majorstua" alt="Blå bar og grønne fløyelsbenker på Kverneriet Majorstua" loading="lazy" src="/assets/img/trio-majorstua.jpg"></figure>
          <h3 class="display-3">Majorstua</h3>
          <span class="kv-eyebrow"><span class="glyph" aria-hidden="true">⋮</span> <span data-i18n="home.card.majorstua">Kirkeveien 64B, Oslo · Burger, bar og nabolagsstemning</span></span>
          <span class="venue-panel__cta" data-i18n="act.explore">Utforsk</span>
        </a>
        <a class="venue-panel" href="/solli/">
          <figure class="photo" style="aspect-ratio:3/4"><img data-bilde="forside.sted.solli" alt="Spisesalen på Kverneriet Solli" loading="lazy" src="/assets/img/trio-solli.jpg"></figure>
          <h3 class="display-3">Solli</h3>
          <span class="kv-eyebrow"><span class="glyph" aria-hidden="true">⋮</span> <span data-i18n="home.card.solli">Henrik Ibsens gate 100, Oslo · Fra lunsj til cocktails</span></span>
          <span class="venue-panel__cta" data-i18n="act.explore">Utforsk</span>
        </a>
        <a class="venue-panel" href="/tonsberg/">
          <figure class="photo" style="aspect-ratio:3/4"><img data-bilde="forside.sted.tonsberg" alt="Bryggeterrassen til Kverneriet Tønsberg med kanalen bak" loading="lazy" src="/assets/img/trio-tonsberg.jpg"></figure>
          <h3 class="display-3">T&oslash;nsberg</h3>
          <span class="kv-eyebrow"><span class="glyph" aria-hidden="true">⋮</span> <span data-i18n="home.card.tonsberg">Rambergveien 15, Tønsberg · Der det hele startet</span></span>
          <span class="venue-panel__cta" data-i18n="act.explore">Utforsk</span>
        </a>
      </div>
"""



def craft_section():
    """«Slik jobber vi» var den tredje like karusellen på rad (Viktor 05.11.2026). Her er det nå
    et bilde fra kjøkkenet og tre fakta, og kortene har fått sin egen side, /maten/."""
    sc = kv.site_copy()
    eb = sc.get('craftEyebrow') or {'no': 'Håndverk, ingen snarveier', 'en': 'Craft, not shortcuts'}
    ti = sc.get('craftTitle') or {'no': 'Slik jobber vi', 'en': 'The way we work'}
    G.add('home.craftEyebrow', eb['no'], eb.get('en') or eb['no']); G.add('home.craftTitle', ti['no'], ti.get('en') or ti['no'])
    G.add('home.craftLede', 'Vi kverner kjøttet selv, bruker tre dager på friesene og lager softisen av Jersey-melk. Det tar lenger tid, men du smaker forskjellen.',
          'We grind the beef ourselves, spend three days on the fries and make our soft serve from Jersey milk. It takes longer, but you can taste the difference.')
    G.add('home.craftCta', 'Les om maten', 'About the food')
    G.add('home.craftAlt', 'Kokk på Kverneriet ler på kjøkkenet', 'A Kverneriet chef laughing in the kitchen')
    fakta = ''
    for it in (sc.get('craftItems') or [])[:3]:
        navn = it['title']['no'].strip().lower()
        s = build_info.CRAFT_STIKKORD.get(navn)
        if not s: continue
        n = re.sub(r'[^a-zæøå]', '', navn)
        G.add(f'home.craft.{n}', it['title']['no'], it['title'].get('en') or it['title']['no'])
        G.add(f'home.craft.{n}.f', s[0], s[1])
        fakta += (f'<li><span class="matbaand__tall" data-i18n="home.craft.{n}.f">{e(s[0])}</span>'
                  f'<span data-i18n="home.craft.{n}">{e(it["title"]["no"])}</span></li>')
    # Rosa bakgrunn, så båndet skiller seg fra karusellene rundt (Henrik 08.11.2026)
    return f'''  <!-- The craft -->
  <section class="section section--tint">
    <div class="wrap">
      <div class="matbaand">
        <a class="matbaand__bilde" href="{kv.url('maten')}" data-track="cta:maten:bilde" aria-hidden="true" tabindex="-1"><img data-bilde="forside.maten" src="/assets/img/folk-kokk.jpg" alt="{e(G._D['no']['home.craftAlt'])}" loading="lazy" decoding="async"></a>
        <div class="matbaand__tekst">
          <header class="sec-head">
            <div class="sec-head__rule"></div>
            <span class="kv-eyebrow" data-i18n="home.craftEyebrow">{e(eb['no'])}</span>
            <h2 class="display-2" data-i18n="home.craftTitle">{e(ti['no'])}</h2>
          </header>
          <p class="lede" data-i18n="home.craftLede">{e(G._D['no']['home.craftLede'])}</p>
          <ul class="matbaand__fakta">{fakta}</ul>
          <a class="btn btn--primary btn--md" href="{kv.url('maten')}" data-track="cta:maten" data-i18n="home.craftCta">Les om maten</a>
        </div>
      </div>
    </div>
  </section>

'''

def add_gen_script(s):
    return re.sub(r'(<script src="/content/i18n\.js[^"]*" defer></script>\n)(?!<script src="/content/i18n-gen\.js)', r'\1<script src="/content/i18n-gen.js" defer></script>\n', s, count=1)

def patch_index():
    s = open('index.html', encoding='utf-8').read()
    s = chrome.apply(s)
    s = modal.apply(s)
    s = s.replace('<main>', '<main id="main">', 1)
    # Bakgrunnsvideoen i toppen. Plakaten er første bilde i videoen, og er det eneste
    # bildet heroen har, så videoen toner ikke inn som de andre. Den gamle plassholderen
    # (data-hero-video, bare PC) fjernes første gang.
    s = re.sub(r'[ \t]*<video class="hero-home__video"[^>]*data-hero-video[^>]*></video>\n?', '', s)
    video, knapp = chrome.bg_video('forside', toning=False, plakat='/assets/video/forside-plakat.jpg', cls='hero-home__video')
    s = _sett_inn_video(s, 'forside', '<section class="hero-home', r'<section class="hero-home[^"]*">', video, knapp, 'index.html')
    # H1 beholder merkevarelinjen. Sted og kategori står i den lille linjen over overskriften, så
    # Google fortsatt leser dem først uten at det er det første gjesten ser, og under overskriften
    # står det gjesten kan komme for (Viktor 05.11.2026). Tittel-taggen er uendret.
    sc = kv.site_copy()
    hs = sc.get('heroSub') or {'no': 'Burgerrestaurant i Oslo og Tønsberg', 'en': 'Burger restaurant in Oslo and Tønsberg'}
    hl = sc.get('heroLede') or {}
    G.add('home.heroSub', hs['no'], hs.get('en') or hs['no'])
    if hl.get('no'): G.add('home.lede', hl['no'], hl.get('en') or hl['no'])
    G.add('home.hoursNote', 'Åpningstider, meny og booking på hver restaurantside.', 'Opening hours, menu and booking on each restaurant page.')
    s, n = re.subn(r'(<div class="hero-home__inner wrap">\n *)<span class="kv-eyebrow"[^\n]*\n',
                   lambda m: f'{m.group(1)}<span class="kv-eyebrow"><span class="glyph" aria-hidden="true">⋮</span> <span data-i18n="home.heroSub">{e(hs["no"])}</span></span>\n',
                   s, count=1)
    if n != 1: raise SystemExit('build: fant ikke den lille linjen i heroen')
    lenker = []
    for slug, no, en in (('lunsj', 'Lunsj', 'Lunch'), ('middag', 'Middag', 'Dinner'), ('cocktails', 'Cocktails', 'Cocktails'), ('late-night', 'Late night', 'Late night')):
        nk = 'home.hero.' + slug.replace('-', '')
        G.add(nk, no, en)
        lenker.append(f'<a href="{kv.url(slug)}" data-track="hero:{slug}" data-i18n="{nk}">{no}</a>')
    # Innrykket varierer med hvordan heroen er bygget, så regexen tar vare på det den fant.
    s, n = re.subn(r'( *)<h1( lang="en")?>[^<]*</h1>\n(?:[ \t]*<p class="hero-home__sub[^\n]*\n)?',
               lambda m: f'{m.group(1)}<h1 lang="en">Handcrafted burgers</h1>\n'
                         f'{m.group(1)}<p class="hero-home__sub hero-home__sub--lenker">{" <span aria-hidden=\"true\">·</span> ".join(lenker)}</p>\n',
               s, count=1)
    if n != 1: raise SystemExit('build: fant ikke h1 i heroen')
    s = re.sub(r'<p class="lede" data-i18n(?:-html)?="home\.lede(?:\.html)?">.*?</p>',
               f'<p class="lede" data-i18n="home.lede">{e(G._D["no"]["home.lede"])}</p>', s, count=1, flags=re.S)
    G.add('home.hoursNote', 'Åpningstider, meny og booking på hver restaurantside.', 'Opening hours, menu and booking on each restaurant page.')

    # «Bestill take-away» står ved siden av «Book bord» og «Se menyen» øverst, og åpner samme vindu som
    # take-away-kortet i karusellen (Viktor 23.11.2026). I september ville de ha den bort, nå tilbake.
    s = re.sub(r'\s*<button class="btn btn--solid btn--lg" type="button" data-order-open data-track="cta:takeaway"[^>]*>[^<]*</button>', '', s, count=1)
    s = re.sub(r'\n[ \t]*<button class="btn btn--outline btn--lg" type="button" data-order-open data-track="cta:hero:takeaway"[^>]*>[^<]*</button>', '', s)
    s, n = re.subn(r'(<div class="hero-home__cta">.*?<a class="btn btn--outline btn--lg" href="/meny/" data-i18n="act.seeMenu">[^<]*</a>)',
                   lambda m: m.group(1) + '\n        <button class="btn btn--outline btn--lg" type="button" data-order-open data-track="cta:hero:takeaway" data-i18n="act.order">Bestill take-away</button>',
                   s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke knappene i heroen')
    # Triptych: riktige alt-tekster og stedslinjer fra venues.json
    s = s.replace('alt="Kyllingburger fra Kverneriet Majorstua"', 'alt="Blå bar og grønne fløyelsbenker på Kverneriet Majorstua"')
    s = s.replace('alt="Uteserveringen på bryggekanten i Tønsberg"', 'alt="Bryggeterrassen til Kverneriet Tønsberg med kanalen bak"')
    # Om-teksten inn i restaurant-seksjonen (#om), FAQ før gavekort
    s, n = re.subn(r'  <!-- story:start -->.*?  <!-- story:end -->', lambda m: '  <!-- story:start -->\n' + carousel.story_section().rstrip('\n') + '\n  <!-- story:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke story-markørene')
    # Dagen hos Kverneriet rett under presselogoene, over oversiktskarusellen (Viktor 05.11.2026)
    if '<!-- dognet:start -->' not in s:
        s = s.replace('  <!-- story:start -->', '  <!-- dognet:start -->\n  <!-- dognet:end -->\n\n  <!-- story:start -->', 1)
    s, n = re.subn(r'  <!-- dognet:start -->.*?  <!-- dognet:end -->', lambda m: '  <!-- dognet:start -->\n' + dognet.section().rstrip('\n') + '\n  <!-- dognet:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke dognet-markørene')
    s, n = re.subn(r'  <!-- cta:start -->.*?  <!-- cta:end -->', lambda m: '  <!-- cta:start -->\n' + cta_section().rstrip('\n') + '\n  <!-- cta:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke cta-markørene')
    s, n = re.subn(r'  <!-- locations:start -->.*?  <!-- locations:end -->', lambda m: '  <!-- locations:start -->\n' + locations_section().rstrip('\n') + '\n  <!-- locations:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke locations-markørene')
    s, n = re.subn(r'  <!-- anledninger:start -->.*?  <!-- anledninger:end -->', lambda m: '  <!-- anledninger:start -->\n' + carousel.occasions_section().rstrip('\n') + '\n  <!-- anledninger:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke anledninger-markørene')
    s, n = re.subn(r'  <!-- takeaway:start -->.*?  <!-- takeaway:end -->', lambda m: '  <!-- takeaway:start -->\n' + takeaway_section().rstrip('\n') + '\n  <!-- takeaway:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke takeaway-markørene')
    s, n = re.subn(r'  <!-- gavekort:start -->.*?  <!-- gavekort:end -->', lambda m: '  <!-- gavekort:start -->\n' + giftcard_section().rstrip('\n') + '\n  <!-- gavekort:end -->', s, count=1, flags=re.S)
    if n != 1: raise SystemExit('build: fant ikke gavekort-markørene')
    s = re.sub(r'  <!-- The craft -->\n  <section class="section(?: section--\w+)?">.*?\n  </section>\n\n', lambda m: craft_section(), s, count=1, flags=re.S)
    s = re.sub(r'  <section class="section[^"]*" id="faq">.*?\n  </section>\n', '', s, count=1, flags=re.S)
    s = s.replace('\n</main>', '\n' + faq.section(faq.general_faq()) + '</main>', 1)
    s = s.replace('<html lang="no">', '<html lang="nb">')
    s = add_gen_script(s)
    # «Stay safe - eat home» er en korona-linje som ikke hører hjemme i tonefallet lenger (ønske fra Kverneriet 06.10.2026)
    s = re.sub(r'<span class="kv-eyebrow"(?: lang="en")?>Stay safe - eat home</span>',
               '<span class="kv-eyebrow" data-i18n="ta.eyebrow">Ta Kverneriet med hjem</span>', s)
    open('index.html', 'w', encoding='utf-8').write(s); print('index.html ok')


def _sett_inn_video(s, navn, seksjon, etter, video, knapp, fil):
    """Legger <video> rett etter mønsteret `etter` og knappen sist i seksjonen som
    starter med `seksjon`. Tåler å kjøres på sin egen utdata."""
    s = re.sub(r'<video class="[^"]*"[^>]*data-src="/assets/video/%s\.mp4"[^>]*></video>' % re.escape(navn), '', s)
    s = re.sub(r'\n?[ \t]*<button class="bg-video__knapp"[^>]*data-bg-video-knapp="%s".*?</button>' % re.escape(navn), '', s, flags=re.S)
    s, n = re.subn(etter, lambda m: m.group(0) + video, s, count=1)
    if n != 1:
        raise SystemExit(f'build: fant ikke plassen til bakgrunnsvideoen «{navn}» i {fil}')
    i = s.index(seksjon); j = s.index('</section>', i)
    return s[:j] + '  ' + knapp + '\n  ' + s[j:]

def patch_takeaway():
    s = open('takeaway/index.html', encoding='utf-8').read()
    s = chrome.apply(s); s = modal.apply(s)
    s = s.replace('<main>', '<main id="main">', 1)
    # Standardteksten settes alltid. En overstyring fra «Tekster på nettsiden» legges oppå til slutt i bygget,
    # og skal forsvinne igjen når feltet tømmes i Studio, også om en lokal bygging er committet.
    s = re.sub(r'<span class="badge"(?: lang="en")?>[^<]*</span>', '<span class="badge" lang="en">Best take-away burger</span>', s, count=1)
    s = re.sub(r'<h1 class="hero-title"([^>]*)>[^<]*</h1>', r'<h1 class="hero-title"\1>Take-away burger i Oslo og Tønsberg</h1>', s, count=1)
    s = s.replace('style="object-position:center 68%"><div class="hero-dark__scrim"', 'style="object-position:center 68%" fetchpriority="high" decoding="async"><div class="hero-dark__scrim"', 1)
    video, knapp = chrome.bg_video('takeaway')
    s = _sett_inn_video(s, 'takeaway', '<section class="hero-dark', r'<img class="hero-dark__img"[^>]*>(?:</picture>)?', video, knapp, 'takeaway/index.html')
    # Bestillingskanalene fra venues.json (nb-Wolt, rel=noopener)
    s = re.sub(r'        <div class="stack-5">\n          <div class="order-group" id="majorstua">.*?\n          <p class="caption" data-i18n="modal.note">',
               lambda m: '        <div class="stack-5">\n          ' + '\n          '.join(modal.order_group(v['slug']).replace('<div class="order-group" data-venue=', '<div class="order-group" id="%s" data-venue=' % v['slug']) for v in V['venues']) + '\n          <p class="caption" data-i18n="modal.note">', s, count=1, flags=re.S)
    s = s.replace('<div class="kv-eyebrow" style="margin-bottom:var(--space-4)" data-i18n="v.orderTitle">Bestill take-away</div>', '<h2 class="display-4" style="margin-bottom:var(--space-4)" data-i18n="v.orderTitle">Bestill take-away</h2>', 1)
    s = re.sub(r'  <section class="section[^"]*" id="faq">.*?\n  </section>\n', '', s, count=1, flags=re.S)
    s = s.replace('\n</main>', '\n' + faq.section(faq.takeaway_faq()) + '</main>', 1)
    s = s.replace('<html lang="no">', '<html lang="nb">')
    s = add_gen_script(s)
    # Når kan jeg hente? Lenke til åpningstidene under bestillingsknappen nederst (Viktor 23.11.2026)
    s = re.sub(r'\n[ \t]*<p class="ta-tider"[^>]*>.*?</p>', '', s)
    s, n = re.subn(r'(<a class="btn btn--primary btn--lg" href="#majorstua" data-order-open data-track="cta:takeaway" data-i18n="act.order">[^<]*</a>\n[ \t]*</div>)',
                   lambda m: m.group(1) + f'\n        <p class="ta-tider" style="margin-top:var(--space-4)">{chrome.hours_link()}</p>', s, count=1)
    if n != 1: raise SystemExit('build: fant ikke bestillingsknappen nederst på take-away-siden')
    # Restaurantnavnene i bestillingskortet lenker til restaurantsidene
    for v in V['venues']:
        label = f'{v["name"]}, {v["city"]}' if v['city'] != v['name'] else v['name']
        s = s.replace(f'<div class="order-group" id="{v["slug"]}" data-venue="{v["slug"]}"><div class="kv-eyebrow">{label}</div>', f'<div class="order-group" id="{v["slug"]}" data-venue="{v["slug"]}"><div class="kv-eyebrow"><a href="{kv.url(v["slug"])}">{label}</a></div>')
    s = s.replace('<button class="btn btn--primary btn--lg" type="button" data-order-open data-track="cta:takeaway" data-i18n="act.order">Bestill take-away</button>', '<a class="btn btn--primary btn--lg" href="#majorstua" data-order-open data-track="cta:takeaway" data-i18n="act.order">Bestill take-away</a>')
    open('takeaway/index.html', 'w', encoding='utf-8').write(s); print('takeaway/index.html ok')

def build_404():
    """404.html (GitHub Pages og de fleste verter plukker den opp automatisk)."""
    G.add('nf.title', 'Fant ikke siden', 'Page not found'); G.add('nf.body', 'Adressen finnes ikke lenger, eller den er skrevet feil. Restaurantene, menyene og booking finner du her:', 'That address no longer exists, or it was mistyped. The restaurants, menus and booking are here:')
    links = ''.join(f'<a class="btn btn--outline btn--md" href="{kv.url(v["slug"])}">{e(v["fullName"])}</a>' for v in V['venues'])
    html = f'''<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fant ikke siden – Kverneriet</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/icons/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/site.css">
<script src="/content/i18n.js" defer></script>
<script src="/content/i18n-gen.js" defer></script>
<script src="/site.js" defer></script>
</head>
<body>

{chrome.header()}
<main id="main">
  <section class="section">
    <div class="wrap wrap--narrow">
      <header class="sec-head"><div class="sec-head__rule"></div><span class="kv-eyebrow">404</span><h1 class="display-2" data-i18n="nf.title">Fant ikke siden</h1></header>
      <p class="lede" style="margin-top:var(--space-5)" data-i18n="nf.body">Adressen finnes ikke lenger, eller den er skrevet feil. Restaurantene, menyene og booking finner du her:</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:var(--space-6)">{links}<a class="btn btn--outline btn--md" href="/meny/" data-i18n="act.menu">Meny</a><a class="btn btn--primary btn--md" href="/majorstua/#booking" data-book-open data-i18n="act.book">Book bord</a></div>
    </div>
  </section>
</main>

{chrome.footer()}
{modal.MODAL}
</body>
</html>
'''
    open('404.html', 'w', encoding='utf-8').write(html); print('404.html ok')

def _om_avsnitt(tekst):
    """Avsnittene i en tekst fra Studio: tom linje gir nytt avsnitt, og *stjerner rundt* gjør teksten fet (som i Viktors e-post)."""
    return [a.strip() for a in re.split(r'\n\s*\n', (tekst or '').strip()) if a.strip()]


def _om_html(avsnitt):
    # *fet* eller **fet**, men ikke en løs stjerne midt i et ord eller to stjerner langt fra hverandre i en fotnote.
    return re.sub(r'(?<![\w*])\*{1,2}(?=\S)([^*\n]+?)(?<=\S)\*{1,2}(?![\w*])', r'<strong>\1</strong>', e(avsnitt))


def _om_kapitler(om):
    """Kapitlene på /om/ fra dokumentet «Om oss (/om/)» (content/about.json, Viktor 02.12.2026). Hvert kapittel får
    bildet ved siden av teksten, og bildet bytter side for hvert kapittel. På mobil står bildet over teksten."""
    ut, nr_med_bilde = '', 0
    for i, k in enumerate(om.get('chapters') or []):
        no_avsnitt = _om_avsnitt((k.get('text') or {}).get('no'))
        if not no_avsnitt: continue
        en_avsnitt = _om_avsnitt((k.get('text') or {}).get('en'))
        if en_avsnitt and len(en_avsnitt) != len(no_avsnitt):
            print(f'  /om/: kapittel {i + 1} har {len(no_avsnitt)} avsnitt på norsk og {len(en_avsnitt)} på engelsk, den engelske teksten står samlet')
            en_avsnitt = ['\n\n'.join(en_avsnitt)] + [''] * (len(no_avsnitt) - 1)
        nokkel = f"omk.{re.sub(r'[^a-z0-9]', '', (k.get('_key') or str(i)).lower()) or i}"
        tekst = ''
        for n, a in enumerate(no_avsnitt):
            en_a = en_avsnitt[n] if en_avsnitt else a
            G.add(f'{nokkel}.p{n + 1}', _om_html(a), _om_html(en_a) if en_a else '')
            tekst += f'          <p data-i18n-html="{nokkel}.p{n + 1}">{_om_html(a)}</p>\n'
        tittel = k.get('title') or {}
        overskrift = ''
        if tittel.get('no'):
            G.add(f'{nokkel}.title', tittel['no'], tittel.get('en') or tittel['no'])
            overskrift = f'          <h2 class="display-3" data-i18n="{nokkel}.title">{e(tittel["no"])}</h2>\n'
        f = k.get('photo') or {}
        if f.get('url'):
            h = k.get('hotspot') or {}
            pos = f' style="object-position:{site_images.posisjon(h)}"' if isinstance(h.get('x'), (int, float)) and isinstance(h.get('y'), (int, float)) else ''
            snu = ' grid-2--flip' if nr_med_bilde % 2 else ''
            nr_med_bilde += 1
            ut += f"""
  <section class="section section--flush-top om-kap">
    <div class="wrap grid-2 grid-2--start{snu}">
      <figure class="photo om-kap__bilde"><img src="{e(f['url'])}" alt="{e(f.get('alt') or '')}" loading="{'eager' if not ut else 'lazy'}" decoding="async"{pos}></figure>
      <div class="om-kap__tekst">
{overskrift}{tekst}      </div>
    </div>
  </section>
"""
        else:
            ut += f"""
  <section class="section section--flush-top om-kap">
    <div class="wrap wrap--narrow om-kap__tekst">
{overskrift}{tekst}    </div>
  </section>
"""
    return ut


def build_about():
    """/om/ – historien om Kverneriet («Les mer om Kverneriet» i CTA-båndet).

    Fra 02.12.2026 står alt i dokumentet «Om oss (/om/)» i Sanity: tittel, ingress og kapitlene med hvert sitt bilde
    (content/about.json). Finnes ikke dokumentet, bygges siden som før av avsnittene i Innstillinger (aboutParagraphs).
    """
    sc = kv.site_copy()
    meta = pages.PAGES['om']
    om = kv.load_json('about.json', {}) or {}
    har_kapitler = any(_om_avsnitt((k.get('text') or {}).get('no')) for k in om.get('chapters') or [])
    t = (om.get('title') if (om.get('title') or {}).get('no') else None) or sc.get('aboutTitle') or {'no': 'Det startet i Tønsberg', 'en': 'It started in Tønsberg'}
    G.add('om.eyebrow', 'Om Kverneriet', 'About Kverneriet')
    G.add('om.visitTitle', 'Besøk oss', 'Visit us')
    G.add('om.title', t['no'], t.get('en') or t['no'])
    # Beskrivelsen må stå i pages.PAGES, for seo_head.py bygger <head>, og:description, JSON-LD og llms.txt derfra.
    if (om.get('seoDescription') or '').strip(): meta['desc'] = om['seoDescription'].strip()[:155]

    if har_kapitler:
        lede = om.get('lede') or {}
        body = ''
        if (lede.get('no') or '').strip():
            G.add('om.lede', lede['no'].strip(), (lede.get('en') or '').strip() or lede['no'].strip())
            body = f'          <p class="lede" data-i18n="om.lede">{e(lede["no"].strip())}</p>\n'
        kapitler = _om_kapitler(om)
    else:
        # Alle avsnittene fra Sanity vises. Tidligere holdt bygget tilbake avsnittet om baren, men Viktor
        # bestemte 05.11.2026 at cocktail-fokuset på nettsiden skal beholdes, og han redigerer teksten selv.
        paras = sc.get('aboutParagraphs') or []
        if not paras:
            raise SystemExit('build: /om/ har ingen tekst å vise – sjekk «Om oss (/om/)» i Sanity')
        body, kapitler = '', ''
        for i, para in enumerate(paras):
            G.add(f'om.p{i + 1}', para['no'], para.get('en') or para['no'])
            cls = ' class="lede"' if i == 0 else ''
            style = '' if i == 0 else ' style="margin-top:var(--space-5);color:var(--text-muted)"'
            body += f'          <p{cls}{style} data-i18n="om.p{i + 1}">{e(para["no"])}</p>\n'

    # Med kapitler står toppen like bred som kapitlene, så venstrekantene flukter.
    topp_wrap = 'wrap om-topp' if har_kapitler else 'wrap wrap--narrow'
    venues = ''.join(
        f'<a class="btn btn--outline btn--md" href="{kv.url(v["slug"])}">{e(v["fullName"])}</a>'
        for v in V['venues'])

    html = f'''<!DOCTYPE html>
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
  <section class="section">
    <div class="{topp_wrap}">
      <nav class="crumbs" aria-label="Brødsmuler"><ol><li><a href="/">Kverneriet</a></li><li><span aria-current="page">Om Kverneriet</span></li></ol></nav>
      <header class="sec-head">
        <div class="sec-head__rule"></div>
        <span class="kv-eyebrow" data-i18n="om.eyebrow">Om Kverneriet</span>
        <h1 class="display-1" data-i18n="om.title">{e(t['no'])}</h1>
      </header>
      <div style="margin-top:var(--space-6)">
{body}      </div>
    </div>
  </section>
{kapitler}
  <section class="section section--flush-top">
    <div class="wrap">
      <figure class="photo" style="aspect-ratio:16/9"><img data-bilde="om.bilde" src="/assets/img/hero-julebord.jpg" alt="Spisesalen på Kverneriet Tønsberg" loading="lazy" decoding="async"></figure>
    </div>
  </section>

  <section class="section section--flush-top">
    <div class="wrap wrap--narrow">
      <header class="sec-head">
        <div class="sec-head__rule"></div>
        <span class="kv-eyebrow" data-i18n="home.locEyebrow">Tre steder</span>
        <h2 class="display-2" data-i18n="om.visitTitle">Besøk oss</h2>
      </header>
      <div class="band-cta" style="margin-top:var(--space-5)">{venues}</div>
      <div class="band-cta" style="margin-top:var(--space-6)">
        <button class="btn btn--primary btn--lg" type="button" data-book-open data-track="lp:om:book" data-i18n="act.book">Book bord</button>
      </div>
    </div>
  </section>
</main>

{chrome.footer()}
{modal.MODAL}
</body>
</html>
'''
    kv.write('om', html)
    print(kv.path('om'), 'ok')


def build_css():
    """Én CSS-fil (tokens + site.css) i stedet for en @import-kjede; Google Fonts lastes fra <head>."""
    css = ''
    for m in re.findall(r'@import url\("([^"?]+)', open('styles.css', encoding='utf-8').read()):
        c = open(m, encoding='utf-8').read()
        c = re.sub(r'@import url\("https://fonts\.googleapis\.com[^"]*"\);\n?', '', c)
        css += f'/* --- {m} --- */\n' + c + '\n'
    css += '/* --- site.css --- */\n' + open('site.css', encoding='utf-8').read()
    open('kverneriet.css', 'w', encoding='utf-8').write(css)
    return hashlib.md5(css.encode()).hexdigest()[:8]

def cache_bust():
    h = build_css()
    js = hashlib.md5(b''.join(open(f, 'rb').read() for f in ['site.js', 'meny.js', 'content/i18n.js', 'content/i18n-gen.js', 'content/menus.js'])).hexdigest()[:8]
    for f in kv.all_files() + ['404.html']:
        if not os.path.exists(f): continue
        s = open(f, encoding='utf-8').read()
        s = re.sub(r'<link rel="stylesheet" href="/styles\.css[^"]*">\n<link rel="stylesheet" href="/site\.css[^"]*">', f'<link rel="stylesheet" href="/kverneriet.css?v={h}">', s)
        s = re.sub(r'href="/kverneriet\.css\?v=[0-9a-f]+"', f'href="/kverneriet.css?v={h}"', s)
        s = re.sub(r'src="(/site\.js|/meny\.js|/content/i18n\.js|/content/i18n-gen\.js|/content/menus\.js)(\?v=[0-9a-z]+)?"', lambda m: f'src="{m.group(1)}?v={js}"', s)
        s = chrome.add_pixel(s)
        s = chrome.add_tracking(s)
        open(f, 'w', encoding='utf-8').write(s)
    print(f'css v={h} js v={js}')

if __name__ == '__main__':
    print('== sider'); build_venue.build(); build_menu.build(); build_landing.build(); build_blog.build(); build_about(); build_faq.build(); build_info.build(); patch_index(); patch_takeaway(); build_404()
    print('== presse'); subprocess.run([sys.executable, 'tools/media.py'], check=True); subprocess.run([sys.executable, 'tools/press.py'], check=True)
    print('== bilder'); images.apply_all(images.build_variants())
    print('== tekster fra Sanity'); site_texts.apply()
    print('== oversettelser'); print(G.write(), 'genererte nøkler')
    print('== head'); seo_head.apply_all(); seo_head.sitemap(); seo_head.llms(); seo_head.redirects(); seo_head.redirect_pages(); seo_head.robots(); seo_head.manifest()
    print('== css/js'); cache_bust()
    print('ferdig', datetime.datetime.now().strftime('%H:%M'))
