#!/usr/bin/env python3
"""Henter innholdet fra Sanity (prosjekt u0hod2sg, datasett production) og skriver content/-filene som
tools/build.py bygger fra: venues.json, menus.js, press.json, landing.json, site-copy.json, blog.json.

Kjør: python3 tools/fetch_sanity.py            (før python3 tools/build.py)
Miljø: SANITY_READ_TOKEN kreves bare hvis datasettet er privat. Uten nett/tilgang beholdes filene som ligger der,
så bygget virker uansett – scriptet avslutter med kode 2 så CI kan velge å stoppe."""
import json, os, sys, urllib.request, urllib.parse, re, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv, site_images
os.chdir(kv.ROOT)

PROJECT, DATASET, API = 'u0hod2sg', 'production', 'v2025-02-19'
TOKEN = os.environ.get('SANITY_READ_TOKEN', '')

def q(groq, params=None):
    url = f'https://{PROJECT}.api.sanity.io/{API}/data/query/{DATASET}?' + urllib.parse.urlencode({'query': groq, 'perspective': 'published', **{f'${k}': json.dumps(v) for k, v in (params or {}).items()}})
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {TOKEN}'} if TOKEN else {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)['result']

IMG = '{"url": @.asset->url, "alt": alt, "w": @.asset->metadata.dimensions.width, "h": @.asset->metadata.dimensions.height}'
def img(field): return f'"{field}": {field}{IMG}'
def imgs(field): return f'"{field}": {field}[]{IMG}'

def special(v):
    """Feltet «Endrede åpningstider» (specialHours): jul, påske og helligdager. Halvferdige rader
    filtreres bort i kv.special_hours(), ikke her, så de fortsatt synes i venues.json."""
    out = []
    for h in v.get('specialHours') or []:
        if not h.get('from'): continue
        r = {'from': h['from'], 'to': h.get('to') or h['from']}
        if h.get('closed'): r['closed'] = True
        else: r.update({k: h[k] for k in ('opens', 'closes', 'barCloses') if h.get(k)})
        out.append(r)
    return out

def tider(v, felt, noekler):
    """Åpningstidene for kjøkken eller bar. En halvferdig rad (en ny, tom rad i Studio, eller en uten dager
    eller klokkeslett) hoppes over med en advarsel. Før 27.11.2026 stoppet en slik rad hele bygget."""
    ut = []
    for h in v.get(felt) or []:
        if not h.get('days') or not all(h.get(k) for k in noekler):
            print(f'fetch_sanity: hopper over en halvferdig rad i {felt} for {v.get("slug")} ({h.get("_key")})'); continue
        ut.append({'days': h['days'], **{k: h[k] for k in noekler}})
    return ut


def pakke(p):
    """En matpakke slik /packages/ og bookingskjemaet bruker den. Tomme lister og tekster tas ikke med."""
    d = {'name': p['name'], 'price': p['price'], 'desc': p.get('desc', '')}
    for k in ('intro', 'introEn'):
        if (p.get(k) or '').strip(): d[k] = p[k].strip()
    for k in ('everyone', 'share', 'everyoneEn', 'shareEn'):
        linjer = [x.strip() for x in p.get(k) or [] if (x or '').strip()]
        if linjer: d[k] = linjer
    return d


def pakker(fra_sanity, forrige):
    """Matpakkene fra Sanity, akkurat slik de står i Studio. Det Viktor sletter der, forsvinner fra nettsiden.
    Er listen tom, beholdes pakkene fra forrige henting."""
    return [pakke(p) for p in fra_sanity] if fra_sanity else forrige


def karusellkort(c):
    """Et kort fra «Karusellene på forsiden» i samme form som site-copy.json. Kort uten bilde eller
    overskrift hoppes over, så et halvferdig kort i Studio ikke kan velte forsiden."""
    foto = c.get('photo') or {}
    if not foto.get('url') or not (c.get('title') or {}).get('no'): return None
    lenke = {'book': '#book', 'order': '#order', 'drinks': '#drinks', 'kids': '#kids', 'giftcard': 'giftcard'}.get(c.get('lenke'))
    if c.get('lenke') == 'side': lenke = c.get('side')
    if c.get('lenke') == 'url': lenke = c.get('url')
    if not lenke: return None
    # Nøkkelen er arrayens _key. Den er unik i listen, også når et kort dupliseres i Studio.
    d = {'key': c['_key'], 'image': foto['url'], 'alt': {'no': foto.get('alt') or '', 'en': foto.get('alt') or ''},
         'title': c['title'], 'href': lenke}
    for k in ('sub', 'stikkord', 'lenketekst'):
        if (c.get(k) or {}).get('no'): d[k] = c[k]
    h = c.get('hotspot') or {}
    if isinstance(h.get('x'), (int, float)) and isinstance(h.get('y'), (int, float)):
        d['pos'] = f'{round(h["x"] * 100)}% {round(h["y"] * 100)}%'
    return d


def main():
    try:
        settings = q(f'*[_id == "siteSettings"][0] {{ ..., craftItems[] {{ ..., {img("photo")} }} }}')
    except Exception as ex:
        print(f'fetch_sanity: fikk ikke kontakt med Sanity ({ex}). Beholder content/ som det er.'); sys.exit(2)
    if not settings:
        print('fetch_sanity: datasettet er tomt (kjør tools/sanity_seed.py + sanity dataset import først). Beholder content/.'); sys.exit(2)

    venues = q(f'*[_type == "venue"] | order(select(slug == "majorstua" => 0, slug == "solli" => 1, 2)) {{ ..., "drinksPdf": drinksPdf.asset->url, "kidsPdf": kidsPdf.asset->url, {img("heroImage")}, {img("aboutImage")}, {imgs("gallery")}, {img("menuPhoto")} }}')
    menus = q(f'*[_type == "menu"] {{ "slug": venue->slug, updated, sections }}')
    press = q(f'*[_type == "pressItem"] | order(order asc) {{ ..., "key": key.current, {img("photo")} }}')
    landing = q(f'*[_type == "landingPage"] {{ ..., {img("heroImage")}, body[] {{ ..., _type == "photo" => {IMG} }} }}')
    posts = q(f'*[_type == "post" && defined(slug.current) && publishedAt <= now()] | order(publishedAt desc) {{ ..., "slug": slug.current, "updatedAt": _updatedAt, {img("mainImage")}, body[] {{ ..., _type == "photo" => {IMG} }} }}')
    faqs = q('*[_type == "faqItem"] | order(order asc) { page, question, answer, order }')
    kort = f'{{ _key, stikkord, title, sub, lenketekst, lenke, side, url, "hotspot": photo.hotspot{{x, y}}, {img("photo")} }}'
    karuseller = q(f'*[_id == "frontCarousels"][0] {{ storyCards[] {kort}, occasionCards[] {kort} }}') or {}
    # Drikkemenyene og barnemenyen (PDF) har eget dokument fra 27.11.2026. Finnes det ikke, brukes feltene på restauranten.
    pdfer = q('*[_id == "menuPdfs"][0] { "kids": kidsPdf.asset->url, "majorstua": drinksMajorstua.asset->url, "solli": drinksSolli.asset->url, "tonsberg": drinksTonsberg.asset->url }')
    rom = q(f'*[_id == "privateRooms"][0] {{ vis, eyebrow, title, intro, seoTitle, seoDescription, rooms[] {{ _key, restaurant, title, text, plasser, "hotspot": photo.hotspot{{x, y}}, {img("photo")} }} }}')
    bilder = q('*[_type == "siteImage"] { key, standardRef, standardAlt, "ref": photo.asset._ref, "url": photo.asset->url, "alt": photo.alt, "hotspot": photo.hotspot{x, y, width, height} }')
    # Om oss (/om/) og selskapsmenyene (/packages/) har egne dokumenter fra 02.12.2026. Mangler de, brukes Innstillinger.
    omoss = q(f'*[_id == "aboutPage"][0] {{ title, lede, seoDescription, chapters[] {{ _key, title, text, "hotspot": photo.hotspot{{x, y, width, height}}, {img("photo")} }} }}')
    pkdok = q('*[_id == "packagesPage"][0] { packagesNote, packages, kidsPrice }') or {}
    matside = q(f'*[_id == "matenPage"][0] {{ eyebrow, title, lede, cards[] {{ _key, stikkord, title, text, lenke, lenketekst, "hotspot": photo.hotspot{{x, y, width, height}}, {img("photo")} }} }}')

    # --- venues.json (samme form som før, + copy/seo)
    old = kv.venues(); oldv = {v['slug']: v for v in old['venues']}
    # Finnes «Selskapsmenyer (/packages/)», gjelder bare det. Feltene i Innstillinger er skjult og brukes bare uten dokumentet.
    pkkilde = pkdok if pkdok else settings
    pk = pkkilde.get('packages') or []
    org = {**old['org'], 'name': settings.get('name') or old['org']['name'], 'legalName': settings.get('legalName') or old['org'].get('legalName'),
           'telephone': settings.get('telephone') or old['org']['telephone'], 'telephoneDisplay': settings.get('telephoneDisplay') or old['org']['telephoneDisplay'],
           'email': settings.get('email') or old['org']['email'], 'founded': settings.get('founded') or old['org']['founded'], 'giftcard': settings.get('giftcard') or old['org']['giftcard'],
           'sameAs': settings.get('sameAs') or old['org']['sameAs'], 'priceRange': settings.get('priceRange') or old['org']['priceRange'],
           'deliveryMarkup': settings.get('deliveryMarkup') or old['org'].get('deliveryMarkup', '15–20 %'),
           'packages': {'note': pkkilde.get('packagesNote') or old['org']['packages']['note'], 'items': pakker(pk, old['org']['packages']['items']),
                        'kids': pkkilde.get('kidsPrice') or old['org']['packages']['kids'], 'kidsNote': settings.get('kidsNote') or old['org']['packages'].get('kidsNote', '')}}
    out_v = []
    for v in venues:
        o = oldv.get(v['slug'], {})
        c = {
            'heroSub': v.get('heroSub') or o.get('copy', {}).get('heroSub'), 'slogan': v.get('slogan') or o.get('copy', {}).get('slogan', ''),  # slogan er {no, en}
            'about1': v.get('about1') or o.get('copy', {}).get('about1'), 'about2': v.get('about2') or o.get('copy', {}).get('about2'),
            'heroImg': v.get('heroImage') if (v.get('heroImage') or {}).get('url') else o.get('copy', {}).get('heroImg'),
            'aboutImg': v.get('aboutImage') if (v.get('aboutImage') or {}).get('url') else o.get('copy', {}).get('aboutImg'),
            'gallery': [g for g in (v.get('gallery') or []) if g.get('url')] or o.get('copy', {}).get('gallery', []),
        }
        out_v.append({
            'slug': v['slug'], 'name': v['name'], 'fullName': v['fullName'], 'city': v['city'], 'area': v.get('area', ''), 'areaCues': v.get('areaCues') or [], 'since': v.get('since', ''),
            'tagline': v.get('tagline', ''), 'address': v['address'], 'geo': {'lat': v['geo']['lat'], 'lng': v['geo']['lng']} if v.get('geo') else o.get('geo'),
            'maps': v.get('maps') or o.get('maps'), 'facebook': v.get('facebook'), 'email': v.get('email'), 'zenchef': v.get('zenchef'), 'groupThreshold': v.get('groupThreshold') or 8,
            'hours': {'kitchen': tider(v, 'kitchen', ('opens', 'closes')), 'bar': tider(v, 'bar', ('closes',)),
                      'special': special(v)},
            'lunch': v.get('lunch', ''), 'channels': {'pickup': (v.get('channels') or {}).get('pickup'), 'wolt': (v.get('channels') or {}).get('wolt'), 'foodora': (v.get('channels') or {}).get('foodora')},
            # Bare fra Sanity: fjernes en PDF i Studio, forsvinner knappen. Feltene på restauranten brukes bare hvis
            # dokumentet «Drikkemeny og barnemeny (PDF)» ikke finnes.
            'menuPdf': {'drinks': pdfer.get(v['slug']), 'kids': pdfer.get('kids')} if pdfer is not None else {'drinks': v.get('drinksPdf'), 'kids': v.get('kidsPdf')},
            'copy': c, 'seo': o.get('seo', {}),
        })
    json.dump({'_comment': f'Generert av tools/fetch_sanity.py {datetime.date.today().isoformat()} – rediger i Sanity, ikke her.', 'org': org, 'venues': out_v}, open('content/venues.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    # --- menus.js
    oldm = kv.menus(); oldmv = {m['slug']: m for m in oldm['venues']}
    key = {a['code']: a['name'] for a in (settings.get('allergenKey') or [])} or oldm['allergenKey']
    mv = []
    for v in out_v:
        m = next((x for x in menus if x['slug'] == v['slug']), None); om = oldmv.get(v['slug'], {})
        sections = []
        for s in (m or {}).get('sections') or []:
            d = {'id': (s.get('id') or {}).get('current') or re.sub(r'[^a-z0-9]+', '-', s['title'].lower()), 'label': s['title'], 'title': s['title']}
            if s.get('intro'): d['intro'] = s['intro']
            d['items'] = [{k: it[k] for k in ('name', 'price', 'description', 'emphasis', 'quote', 'allergens', 'maybeAllergens') if it.get(k)} for it in s.get('items') or []]
            if s.get('upgrades'): d['upgradesTitle'] = s.get('upgradesTitle') or 'Extras'; d['upgrades'] = [{k: u.get(k, '') for k in ('name', 'note', 'delta', 'allergens') if u.get(k) or k == 'delta'} for u in s['upgrades']]
            if s.get('dips'): d['dipsTitle'] = s.get('dipsTitle') or 'Dips'; d['dips'] = [{k: u.get(k, '') for k in ('name', 'note', 'delta', 'allergens') if u.get(k) or k == 'delta'} for u in s['dips']]
            sections.append(d)
        photo = next((x for x in venues if x['slug'] == v['slug']), {}).get('menuPhoto') or {}
        mv.append({'slug': v['slug'], 'name': v['name'], 'city': v['city'], 'tagline': v['tagline'], 'venuePage': f'/{v["slug"]}/', 'menuPage': f'/{v["slug"]}/menu/', 'pickup': v['channels']['pickup'], 'zenchef': v['zenchef'],
                   'menu': {'updated': (m or {}).get('updated') or om.get('menu', {}).get('updated'), 'source': 'Sanity', 'photo': photo.get('url') or om.get('menu', {}).get('photo'), 'photoLabel': photo.get('alt') or om.get('menu', {}).get('photoLabel', ''),
                            'drinksPdf': v['menuPdf']['drinks'], 'kidsPdf': v['menuPdf']['kids'], 'sections': sections or om.get('menu', {}).get('sections', [])}})
    open('content/menus.js', 'w', encoding='utf-8').write('// Generert av tools/fetch_sanity.py – rediger menyene i Sanity, ikke her.\nwindow.KV_CONTENT=' + json.dumps({'allergenKey': key, 'venues': mv}, ensure_ascii=False, indent=2) + ';\n')

    # --- press.json (samme felter som media.py bruker)
    json.dump([{'_id': p['_id'], 'key': p['key'], 'outlet': p['outlet'], 'title': p['title'], 'date': (p.get('date') or '')[:4], 'url': p['url'], 'rating': p.get('rating') or '', 'quote': p['quote'], 'venue': p['venue'],
                'photo': (p.get('photo') or {}).get('url', ''), 'alt': (p.get('photo') or {}).get('alt', ''), 'featured': p.get('featured', True), 'isoDate': p.get('date')} for p in press],
              open('content/press.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # --- landing.json (tekst fra Sanity, fakta/others/media fra gammel fil når de ikke er satt)
    oldl = {l['slug']: l for l in kv.landing()}
    out_l = []
    for slug in kv.LANDING_SLUGS:
        o = oldl.get(slug, {}); l = next((x for x in landing if x['slug'] == slug), None) or {}
        d = dict(o)
        for k_s, k_o in (('seoTitle', 'seoTitle'), ('seoDescription', 'seoDescription'), ('eyebrow', 'eyebrow'), ('h1', 'h1'), ('sub', 'sub'), ('sectionEyebrow', 'sec_eyebrow'), ('h2', 'h2'), ('factsTitle', 'facts_title'), ('factsNote', 'facts_note')):
            if l.get(k_s): d[k_o] = l[k_s]
        if l.get('body'): d['body'] = l['body']
        if l.get('facts'): d['facts'] = [[f['label'], f['text']] + ([f['href']] if f.get('href') else []) for f in l['facts']]
        if (l.get('heroImage') or {}).get('url'): d['img'] = l['heroImage']['url']; d['imgAlt'] = l['heroImage'].get('alt', d.get('imgAlt', ''))
        d['slug'] = slug; out_l.append(d)
    json.dump(out_l, open('content/landing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # --- site-copy.json + blog.json
    sc = kv.site_copy()
    for k in ('brandStory', 'aboutTitle', 'heroSub', 'heroLede', 'craftEyebrow', 'craftTitle', 'blogTitle', 'blogIntro'):
        if settings.get(k) and settings[k].get('no'): sc[k] = settings[k]
    if settings.get('aboutParagraphs'): sc['aboutParagraphs'] = [p for p in settings['aboutParagraphs'] if p.get('no')]
    # Karusellene: er listen tom i Sanity, står kortene i site-copy.json igjen (standarden i repoet).
    for felt in ('storyCards', 'occasionCards'):
        kort_ = [k for k in (karusellkort(c) for c in karuseller.get(felt) or []) if k]
        if kort_: sc[felt] = kort_
    if settings.get('craftItems'):
        sc['craftItems'] = [{'image': (c.get('photo') or {}).get('url') or '/assets/img/craft-grind.jpg', 'alt': (c.get('photo') or {}).get('alt', ''), 'title': c['title'], 'body': c['body']}
                            for c in settings['craftItems'] if c.get('title', {}).get('no')]
    sc['faqExtra'] = faqs
    json.dump(sc, open('content/site-copy.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(posts, open('content/blog.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # --- private-rooms.json: siden /private-rom/ (Chambre Séparée), se build_private_rooms() i tools/build_info.py
    json.dump(rom or {}, open('content/private-rooms.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # --- about.json: Om oss-siden, se build_about() i tools/build.py. Uten dokumentet bygges siden av aboutParagraphs.
    json.dump(omoss or {}, open('content/about.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # --- maten.json: /maten/ og de tre faktaene på forsiden, se matkort() i tools/build_info.py. Uten dokumentet brukes craftItems.
    json.dump(matside or {}, open('content/maten.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # --- site-images.json: bare bildene Kverneriet har byttet under «Bilder på nettsiden», se tools/site_images.py
    json.dump(site_images.fra_sanity(bilder), open('content/site-images.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # --- site-texts.json: bare tekstene Kverneriet har endret. Tomt felt betyr standardteksten, se tools/site_texts.py.
    tekster = q('*[_type == "siteText" && (defined(no) || defined(en))] | order(key asc) { key, no, en }')
    json.dump({t['key']: {k: t[k] for k in ('no', 'en') if (t.get(k) or '').strip()} for t in tekster if t.get('key')},
              open('content/site-texts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # --- redigering-kart.json: hvilke tekster og bilder som har sitt eget dokument i Studio. redigering.js bruker det
    # til å gjøre dem klikkbare i «Rediger på siden», og bare dem, så et klikk aldri åpner et dokument som ikke finnes.
    # Tekstene på karusellkortene og de andre sidene med egne dokumenter (site_texts.KORT) har gamle siteText-dokumenter
    # som ikke styrer noe lenger. De tas ut, så et klikk går til kortet (kv.kilde i carousel.py) og ikke til en død tekst.
    from site_texts import KORT
    kart = q('{"tekster": *[_type == "siteText" && defined(key)].key, "bilder": *[_type == "siteImage" && defined(key)].key}')
    json.dump({'tekster': sorted(k for k in set(kart.get('tekster') or []) if not KORT.match(k)), 'bilder': sorted(set(kart.get('bilder') or []))},
              open('content/redigering-kart.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'fetch_sanity: {len(venues)} restauranter, {len(menus)} menyer, {len(press)} omtaler, {len(landing)} landingssider, {len(posts)} innlegg, {len(faqs)} ekstra FAQ, {len(tekster)} endrede tekster')

if __name__ == '__main__':
    main()
