#!/usr/bin/env python3
"""Bilder på nettsiden: bildene som står i koden, kan byttes i Sanity (Viktor 26.11.2026).

Hvert bilde i malene har data-bilde="<nøkkel>". I Sanity finnes ett dokument per nøkkel under
«Bilder på nettsiden», med bildet som står der i dag. tools/fetch_sanity.py skriver det Viktor har
endret til content/site-images.json, og swap() setter det inn før images.py lager srcset og webp.
Står bildet urørt i Sanity, brukes filen i assets/img som før, så ingenting endrer seg på siden.

Bildene som allerede har en plass i Sanity, står der fortsatt: karusellene, restaurantsidene
(toppbilde, om-bilde, galleri og menybilde), presseomtalene, «Slik jobber vi» og blogginnleggene.

Nye bilder: legg data-bilde="<nøkkel>" på <img> og en linje i PLASSER. Kjør så fra studio-kverneriet/:
  npx sanity exec scripts/bilder.ts --with-user-token
Det lager dokumentet i Sanity med bildet som står der i dag. Dokumenter som finnes, får bare ny
plassering og tekst. Bildet Viktor har valgt, røres aldri.

Kjør `python3 tools/site_images.py plasser` for å se listen med bildene som står der i dag."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv

OMRADER = ['Forsiden', 'Take-away', 'Landingssidene', 'Restaurantsidene', 'Om Kverneriet']

# nøkkel, område, side, hvor bildet står, standardbilde (None: står i content/landing.json), object-position
# Standardbildet brukes når Viktor fjerner bildet i Sanity. Det trengs for sidene som er skrevet for hånd
# (takeaway/index.html), siden de ikke lages på nytt hver gang. De andre sidene lages på nytt.
PLASSER = [
    ('forside.dagen.lunsj', 'Forsiden', '/', '«Dagen hos Kverneriet», steg 1: Lunsj', '/assets/img/hero-lunsj.jpg', None),
    ('forside.dagen.middag', 'Forsiden', '/', '«Dagen hos Kverneriet», steg 2: Middag', '/assets/img/hero-grupper.jpg', None),
    ('forside.dagen.latenight', 'Forsiden', '/', '«Dagen hos Kverneriet», steg 3: Late night', '/assets/img/ln-hero.jpg', None),
    ('forside.sted.majorstua', 'Forsiden', '/', '«Restaurantene»: kortet for Majorstua', '/assets/img/trio-majorstua.jpg', None),
    ('forside.sted.solli', 'Forsiden', '/', '«Restaurantene»: kortet for Solli', '/assets/img/trio-solli.jpg', None),
    ('forside.sted.tonsberg', 'Forsiden', '/', '«Restaurantene»: kortet for Tønsberg', '/assets/img/trio-tonsberg.jpg', None),
    ('forside.om', 'Forsiden', '/', 'Det brede båndet «Om Kverneriet – Det startet i Tønsberg»', '/assets/img/hero-julebord.jpg', None),
    ('forside.maten', 'Forsiden', '/', 'Det rosa båndet om maten (lenker til /maten/)', '/assets/img/folk-kokk.jpg', None),
    ('forside.takeaway.1', 'Forsiden', '/', 'Båndet «Ta Kverneriet med hjem», bilde 1 av 3. De tre bildene toner over i hverandre under videoen.', '/assets/img/ta-gate.jpg', None),
    ('forside.takeaway.2', 'Forsiden', '/', 'Båndet «Ta Kverneriet med hjem», bilde 2 av 3', '/assets/img/ta-pakking.jpg', None),
    ('forside.takeaway.3', 'Forsiden', '/', 'Båndet «Ta Kverneriet med hjem», bilde 3 av 3', '/assets/img/ta-emballasje.jpg', None),
    ('forside.gavekort', 'Forsiden', '/', 'Gavekort, ved siden av «Kjøp gavekort»', '/assets/img/g-burger.jpg', None),

    ('takeaway.topp', 'Take-away', '/takeaway/', 'Toppbildet. Det vises før videoen starter, og når videoen er stoppet.', '/assets/img/ta-hero.jpg', 'center 68%'),
    ('takeaway.omtale.1', 'Take-away', '/takeaway/', 'Ved siden av omtale 1 (eskene)', '/assets/img/ta-press-boxes.jpg', None),
    ('takeaway.omtale.2', 'Take-away', '/takeaway/', 'Ved siden av omtale 2 (burgeren)', '/assets/img/ta-press-burger.jpg', None),
    ('takeaway.omtale.3', 'Take-away', '/takeaway/', 'Ved siden av omtale 3 (friesene)', '/assets/img/ta-press-fries.jpg', None),
    ('takeaway.omtale.4', 'Take-away', '/takeaway/', 'Ved siden av omtale 4 (innpakket burger)', '/assets/img/ta-band.jpg', None),

    ('side.lunsj.topp', 'Landingssidene', '/lunsj/', 'Lunsj: toppbildet', None, None),
    ('side.middag.topp', 'Landingssidene', '/middag/', 'Middag: toppbildet', None, None),
    ('side.julebord.topp', 'Landingssidene', '/julebord/', 'Julebord: toppbildet', None, None),
    ('side.selskap.topp', 'Landingssidene', '/selskap/', 'Selskap: toppbildet', None, None),
    ('side.cocktails.topp', 'Landingssidene', '/cocktails/', 'Cocktails: toppbildet', None, None),
    ('side.late-night.topp', 'Landingssidene', '/late-night/', 'Late night: toppbildet', None, None),
    ('side.late-night.galleri.1', 'Landingssidene', '/late-night/', 'Late night: bilde 1 av 3 i raden under teksten', None, None),
    ('side.late-night.galleri.2', 'Landingssidene', '/late-night/', 'Late night: bilde 2 av 3 i raden under teksten', None, None),
    ('side.late-night.galleri.3', 'Landingssidene', '/late-night/', 'Late night: bilde 3 av 3 i raden under teksten', None, None),
    ('side.fries.topp', 'Landingssidene', '/fries/', 'Fries: toppbildet', None, None),
    ('side.fries.galleri.1', 'Landingssidene', '/fries/', 'Fries: bilde 1 av 2 i raden under teksten', None, None),
    ('side.fries.galleri.2', 'Landingssidene', '/fries/', 'Fries: bilde 2 av 2 i raden under teksten', None, None),
    ('side.soft-serve.topp', 'Landingssidene', '/soft-serve/', 'Soft serve: toppbildet', None, None),
    ('side.soft-serve.galleri.1', 'Landingssidene', '/soft-serve/', 'Soft serve: bilde 1 av 3 i raden under teksten', None, None),
    ('side.soft-serve.galleri.2', 'Landingssidene', '/soft-serve/', 'Soft serve: bilde 2 av 3 i raden under teksten', None, None),
    ('side.soft-serve.galleri.3', 'Landingssidene', '/soft-serve/', 'Soft serve: bilde 3 av 3 i raden under teksten', None, None),

    ('bar.majorstua', 'Restaurantsidene', '/majorstua/', 'Baren på Majorstua. Står på /majorstua/ og på /cocktails/.', '/assets/img/bar-majorstua.jpg', None),
    ('bar.solli', 'Restaurantsidene', '/solli/', 'Baren på Solli. Står på /solli/ og på /cocktails/.', '/assets/img/bar-solli.jpg', None),
    ('bar.tonsberg', 'Restaurantsidene', '/tonsberg/', 'Baren i Tønsberg. Står på /tonsberg/ og på /cocktails/.', '/assets/img/bar-tonsberg.jpg', None),

    ('om.bilde', 'Om Kverneriet', '/om/', 'Det brede bildet under teksten på /om/', '/assets/img/hero-julebord.jpg', None),
]
# takeaway/index.html lages ikke på nytt, så alt-teksten og plasseringen der må huskes her. Da kommer de
# tilbake når Viktor fjerner bildet eller hotspoten i Sanity.
HANDSKREVET = {
    'takeaway.topp': ('Kverneriets take-away-esker i naturmaterialer på et piknikteppe', 'center 68%'),
    'takeaway.omtale.1': ('Kverneriets take-away-esker med «Awesome food for awesome people»-trykk', None),
    'takeaway.omtale.2': ('Burger i innpakning', None),
    'takeaway.omtale.3': ('Fries, nærbilde', None),
    'takeaway.omtale.4': ('Innpakket take-away-burger', None),
}
# Sanity krever alt-tekst. Disse to bildene er pynt bak det første og har tom alt på nettsiden (aria-hidden),
# så teksten her brukes bare i Studio.
RESERVE_ALT = {'forside.takeaway.2': 'Take-away pakkes på Kverneriet', 'forside.takeaway.3': 'Emballasjen til take-away fra Kverneriet'}
PLASS = {p[0]: dict(omrade=p[1], side=p[2], hvor=p[3], standard=p[4], pos=p[5]) for p in PLASSER}


def landingsbilde(slug, nr=None):
    """Bildet som står i content/landing.json i dag: toppbildet, eller bilde nr i galleriet."""
    l = next((x for x in kv.landing() if x['slug'] == slug), {})
    if nr is None: return l.get('img'), l.get('imgAlt', '')
    g = (l.get('gallery') or [])[nr - 1]
    return g[0], g[1]


def standard(key):
    """(bilde, alt-tekst) som står på nettsiden når ingenting er endret i Sanity."""
    p = PLASS[key]
    if p['standard']: return p['standard'], None
    m = re.match(r'side\.([a-z-]+)\.(topp|galleri\.(\d))$', key)
    return landingsbilde(m.group(1), int(m.group(3)) if m.group(3) else None)


def endringer():
    """Det Viktor har endret i Sanity (content/site-images.json, laget av fetch_sanity.py)."""
    return kv.load_json('site-images.json', {}) or {}


def attr(key):
    """data-bilde-attributtet til malene."""
    if key not in PLASS: raise SystemExit(f'site_images: ukjent bilde «{key}». Legg det inn i PLASSER.')
    return f'data-bilde="{key}"'


def src(key, standard_src):
    """Bildet som skal stå på plassen: det fra Sanity hvis Viktor har byttet det."""
    return (endringer().get(key) or {}).get('url') or standard_src


TAG = re.compile(r'<img\b[^>]*\bdata-bilde="([a-z0-9.-]+)"[^>]*>')


def _sett(tag, navn, verdi):
    if re.search(rf'\s{navn}="[^"]*"', tag): return re.sub(rf'(\s{navn}=")[^"]*(")', lambda m: m.group(1) + verdi + m.group(2), tag, count=1)
    return tag[:-1].rstrip() + f' {navn}="{verdi}">'


def _posisjon(tag, pos):
    stil = re.search(r'\sstyle="([^"]*)"', tag)
    regler = [r.strip() for r in (stil.group(1) if stil else '').split(';') if r.strip() and not r.strip().startswith('object-position')]
    return _sett(tag, 'style', ';'.join(regler + [f'object-position:{pos}']))


def _uten_posisjon(tag):
    stil = re.search(r'\sstyle="([^"]*)"', tag)
    if not stil: return tag
    regler = [r.strip() for r in stil.group(1).split(';') if r.strip() and not r.strip().startswith('object-position')]
    return tag.replace(stil.group(0), f' style="{";".join(regler)}"' if regler else '', 1)


def swap(html, over=None):
    """Setter inn bildene fra Sanity. Kjøres av images.imgopt etter unwrap(), så <picture> er borte og
    srcset lages på nytt for det nye bildet. Tåler å kjøres på sin egen utdata."""
    over = endringer() if over is None else over

    def en(m):
        tag, key = m.group(0), m.group(1)
        p = PLASS.get(key)
        if not p: raise SystemExit(f'site_images: ukjent bilde «{key}» på siden. Legg det inn i PLASSER.')
        o = over.get(key) or {}
        ny = o.get('url') or p['standard']
        if ny:
            tag = re.sub(r'\s(srcset|sizes|width|height)="[^"]*"', '', tag)
            tag = _sett(tag, 'src', ny)
        hand = HANDSKREVET.get(key)
        alt = o.get('alt') or (hand and hand[0])
        if alt and 'aria-hidden="true"' not in tag: tag = _sett(tag, 'alt', kv.esc(alt))
        # Hotspot fra Sanity. Er bildet byttet uten hotspot, står det midt i, ikke der det gamle bildet sto.
        pos = o.get('pos') or ('50% 50%' if o.get('url') else p['pos'])
        if pos: tag = _posisjon(tag, pos)
        elif hand: tag = _uten_posisjon(tag)
        return tag
    return TAG.sub(en, html)


def posisjon(h):
    """object-position fra hotspoten i Sanity, slik at hele hotspot-området står synlig på så mange skjermformater
    som mulig (Henrik 01.12.2026: ansiktene på forsiden skal alltid synes). Med object-fit: cover og object-position p
    ligger bildeutsnittet [p·(1−v), p·(1−v)+v], der v er andelen av bildet som synes. Området [c−s/2, c+s/2] får best
    plass når p = (c − s/2) / (1 − s). Uten størrelse på hotspoten brukes midtpunktet som før."""
    def akse(c, s):
        if not isinstance(s, (int, float)) or s <= 0 or s >= 1: return c
        return min(1, max(0, (c - s / 2) / (1 - s)))
    return f'{round(akse(h["x"], h.get("width")) * 100, 1):g}% {round(akse(h["y"], h.get("height")) * 100, 1):g}%'


def fra_sanity(docs):
    """content/site-images.json fra dokumentene i Sanity. Bare det som er endret, kommer med:
    et annet bilde enn det som sto der da dokumentet ble laget, ny alt-tekst eller en hotspot."""
    ut = {}
    for d in docs:
        key = d.get('key')
        if key not in PLASS: continue
        e = {}
        if d.get('ref') and d.get('url') and d['ref'] != d.get('standardRef'): e['url'] = d['url']
        if d.get('ref') and (d.get('alt') or '').strip() and d['alt'].strip() != (d.get('standardAlt') or '').strip(): e['alt'] = d['alt'].strip()
        h = d.get('hotspot') or {}
        if d.get('ref') and isinstance(h.get('x'), (int, float)) and isinstance(h.get('y'), (int, float)):
            e['pos'] = posisjon(h)
        if e: ut[key] = e
    return ut


def plasser():
    """Listen scripts/bilder.ts lager dokumentene fra, med bildet og alt-teksten som står der i dag."""
    alt_i_html = {}
    for f in kv.all_files():
        if not os.path.exists(f): continue
        for m in TAG.finditer(open(f, encoding='utf-8').read()):
            a = re.search(r'\salt="([^"]*)"', m.group(0))
            if a and a.group(1): alt_i_html.setdefault(m.group(1), a.group(1))
    ut = []
    for i, (key, omrade, side, hvor, _, _) in enumerate(PLASSER):
        bilde, alt = standard(key)
        alt = alt or alt_i_html.get(key, '') or RESERVE_ALT.get(key, '')
        alt = alt.replace('&amp;', '&').replace('&quot;', '"').replace('&#x27;', "'").replace('&lt;', '<').replace('&gt;', '>')
        ut.append({'_id': 'bilde-' + key.replace('.', '-'), 'key': key, 'omrade': omrade, 'side': 'kverneriet.no' + side,
                   'hvor': hvor, 'rekkefolge': i, 'standard': bilde, 'alt': alt})
    return ut


if __name__ == '__main__':
    if sys.argv[1:] == ['plasser']: print(json.dumps(plasser(), ensure_ascii=False, indent=1))
    else: print(__doc__)
