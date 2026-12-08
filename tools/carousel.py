#!/usr/bin/env python3
"""Én karusellkomponent, brukt to steder på forsiden (ønske fra Kverneriet 21.10.2026).

Kortene ligger side om side i et scroll-snap-spor. Hele kortet er klikkbart, og under
teksten står en diskré lenke – ingen primærknapp, så den ikke konkurrerer med «Book bord»
øverst på siden. Piler og prikker legges på av site.js; uten JavaScript kan sporet dras.

Rekkefølgen kommer fra innholdet, så kunden kan dra kortene rundt i Sanity når sesongen
skifter. Det var hele poenget med bestillingen. Kortene redigeres i Studio under «Karusellene
på forsiden» (dokumentet frontCarousels, Viktor 23.11.2026). fetch_sanity.py skriver dem til
storyCards og occasionCards i content/site-copy.json. Er listene tomme i Sanity, brukes kortene
som står i site-copy.json i repoet.

Tekstene på kortene redigeres på kortet, ikke under «Tekster på nettsiden». site_texts.py hopper
derfor over nøklene story.* og occ.*, ellers ville en gammel overstyring der lagt seg oppå kortet.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv, i18n_gen as G

e = kv.esc
ORG = kv.venues()['org']


# Drikke- og barnemenyene er tre PDF-er, én per restaurant. Kortet går til menysiden, der alle tre står.
PDF_ANKER = {'#drinks': 'drikkemeny', '#kids': 'barnemeny'}


def _href(h, k):
    """Kortets mål. #book og #order åpner modalen, #drinks og #kids går til PDF-ene på /meny/,
    en adresse som begynner med http åpnes i ny fane, og resten er sider på nettstedet (navnet i kv.PAGES)."""
    spor = f'data-track="kort:{e(k)}"'
    if h == '#book':  return None, f'data-book-open {spor}'
    if h == '#order': return None, f'data-order-open {spor}'
    if h in PDF_ANKER: return f'{kv.url("meny")}#{PDF_ANKER[h]}', spor
    if h == 'giftcard': return ORG['giftcard'], f'target="_blank" rel="noopener" {spor}'
    if h.startswith(('http://', 'https://')): return h, f'target="_blank" rel="noopener" {spor}'
    if h == 'private-rom' and h not in kv.PAGES: return kv.url('selskap'), spor  # siden er skjult i Sanity
    if h not in kv.PAGES:
        print(f'  karusell: ukjent side «{h}» på kortet «{k}», lenker til forsiden'); return '/', spor
    return kv.url(h), spor


def sporingsnavn(c):
    """Navnet kortet har i GA4 (data-track="kort:…"). Kortene fra før har lesbare nøkler. Et kort laget i Studio
    får en tilfeldig _key med tall i, og da brukes overskriften i stedet, så rapporten fortsatt kan leses."""
    k = c['key']
    if not re.search(r'\d', k): return k
    return re.sub(r'[^a-z0-9æøå]+', '-', c['title']['no'].lower()).strip('-')[:40] or k


def card(c, nokkel):
    """Ett kort. Lenken nederst er en lenke, ikke en knapp.

    Stikkordet ligger som en pille nederst til venstre på bildet. Det skal være et
    operativt faktum – klokkeslett, antall personer eller pris fra – fordi det er
    det gjesten leter etter når hun bestemmer seg få timer før besøket.
    """
    tit, sub, alt = c['title'], c.get('sub') or {}, c.get('alt') or {}
    lt = c.get('lenketekst') or {'no': 'Les mer', 'en': 'Read more'}
    k = f'{nokkel}.{c["key"]}'
    # Klikk-for-å-redigere: hele kortet (bilde, stikkord, tittel og tekst) åpner kortet i frontCarousels
    KK = kv.kilde('frontCarousels', 'frontCarousels', f'{"storyCards" if nokkel == "story" else "occasionCards"}:{c["key"]}')
    G.add(f'{k}.title', tit['no'], tit.get('en') or tit['no'])
    if sub.get('no'): G.add(f'{k}.sub', sub['no'], sub.get('en') or sub['no'])
    G.add(f'{k}.cta', lt['no'], lt.get('en') or lt['no'])

    stikk = c.get('stikkord') or {}
    pille = ''
    if stikk.get('no'):
        G.add(f'{k}.pille', stikk['no'], stikk.get('en') or stikk['no'])
        pille = f'<span class="kort__pille" data-i18n="{k}.pille">{e(stikk["no"])}</span>'

    pos = f' style="object-position:{e(c["pos"])}"' if c.get('pos') else ''
    bilde = (f'<figure class="kort__bilde"><img src="{c["image"]}" alt="{e(alt.get("no",""))}" '
             f'loading="lazy" decoding="async"{pos}>{pille}</figure>') if c.get('image') else ''
    sub_html = f'<p class="kort__sub" data-i18n="{k}.sub">{e(sub["no"])}</p>' if sub.get('no') else ''

    # href=None betyr et kort som bare skal leses – «Slik jobber vi» peker ingen steder
    # ennå. Da blir det en div uten lenketekst, ikke en knapp som ikke gjør noe.
    if c.get('href') is None:
        return (f'<div class="kort kort--flat"{KK}>{bilde}<div class="kort__tekst">'
                f'<h3 class="kort__tit" data-i18n="{k}.title">{e(tit["no"])}</h3>'
                f'{sub_html}</div></div>')

    href, attrs = _href(c['href'], sporingsnavn(c))
    opn = f'<a class="kort" href="{e(href)}" {attrs}{KK}>' if href else f'<button class="kort" type="button" {attrs}{KK}>'
    return (f'{opn}{bilde}<div class="kort__tekst">'
            f'<h3 class="kort__tit" data-i18n="{k}.title">{e(tit["no"])}</h3>'
            f'{sub_html}'
            f'<span class="kort__lenke" data-i18n="{k}.cta">{e(lt["no"])}</span>'
            f'</div></{"a" if href else "button"}>')


_PIL = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>')
# Hånd med piler til «Sveip for å se mer» (Viktors skisse 23.11.2026). Vises bare på berøringsskjerm.
_HAAND = ('<svg class="kar__hint-ikon" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 6h6M2 6l2-2M2 6l2 2M22 6h-6M22 6l-2-2M22 6l-2 2"/>'
          '<path d="M10 21v-2.5l-2.6-3.4a1.4 1.4 0 0 1 2.2-1.7l1.4 1.7V7.5a1.5 1.5 0 0 1 3 0v4l3.3.7a2 2 0 0 1 1.6 2.2l-.5 4.1V21"/></svg>')


def track(items, nokkel, label):
    """Selve sporet med piler og prikker. Samme markup begge stedene den brukes.

    Pilene står på hver side av sporet, midt på bildene, så det synes at det er flere kort
    (Viktor 23.11.2026). Prikkene står under. «Sveip for å se mer» vises på berøringsskjerm
    til gjesten har sveipet første gang, se site.js."""
    if not items: raise SystemExit(f'karusell «{nokkel}»: ingen kort')
    G.add('kar.prev', 'Forrige', 'Previous')
    G.add('kar.next', 'Neste', 'Next')
    G.add('kar.hint', 'Sveip for å se mer', 'Swipe to see more')
    kort = ''.join(card(c, nokkel) for c in items)
    prikker = ''.join(
        f'<button type="button" class="kar__prikk" data-kar-goto="{i}" aria-label="{i+1} av {len(items)}"'
        f'{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(len(items)))
    return (f'<div class="kar" data-kar aria-roledescription="carousel" aria-label="{e(label)}">\n'
            f'        <div class="kar__spor" tabindex="0">{kort}</div>\n'
            f'        <button type="button" class="kar__pil kar__pil--forrige is-borte" data-kar-prev aria-label="Forrige" data-i18n-label="kar.prev">{_PIL.format(d="M15 5l-7 7 7 7")}</button>\n'
            f'        <button type="button" class="kar__pil kar__pil--neste" data-kar-next aria-label="Neste" data-i18n-label="kar.next">{_PIL.format(d="M9 5l7 7-7 7")}</button>\n'
            f'        <p class="kar__hint" aria-hidden="true" hidden>{_HAAND}<span data-i18n="kar.hint">Sveip for å se mer</span></p>\n'
            f'        <div class="kar__styring">\n'
            f'          <div class="kar__prikker">{prikker}</div>\n'
            f'        </div>\n      </div>')


def story_section():
    """Karusellen med Viktors seks budskap, rett under presselogoene."""
    items = kv.site_copy().get('storyCards') or []
    G.add('home.storyEyebrow', 'Hos Kverneriet', 'At Kverneriet')
    G.add('home.storyTitle', 'Hva vil du ha i dag?', 'What are you after today?')
    return ('  <section class="section section--flush-top" id="story">\n    <div class="wrap">\n'
            '      <header class="sec-head"><div class="sec-head__rule"></div>'
            '<span class="kv-eyebrow" data-i18n="home.storyEyebrow">Hos Kverneriet</span>'
            '<h2 class="display-2" data-i18n="home.storyTitle">Hva vil du ha i dag?</h2></header>\n'
            f'      {track(items, "story", "Hos Kverneriet")}\n'
            '    </div>\n  </section>\n')


def occasions_section():
    """Den andre karusellen (ønske fra Kverneriet 21.10.2026). Kortene lå lenge fast her i koden.
    Nå kommer de fra «Karusellene på forsiden» i Sanity som den første (Viktor 23.11.2026)."""
    items = kv.site_copy().get('occasionCards') or []
    G.add('home.occEyebrow', 'Lunsj, kveld og fest', 'Lunch, evening and celebration')
    G.add('home.occTitle', 'Anledninger', 'Occasions')
    return ('  <section class="section section--flush-top" id="anledninger">\n    <div class="wrap">\n'
            '      <header class="sec-head"><div class="sec-head__rule"></div>'
            '<span class="kv-eyebrow" data-i18n="home.occEyebrow">Lunsj, kveld og fest</span>'
            '<h2 class="display-2" data-i18n="home.occTitle">Anledninger</h2></header>\n'
            f'      {track(items, "occ", "Anledninger")}\n'
            '    </div>\n  </section>\n')


if __name__ == '__main__':
    print(story_section()[:900])
