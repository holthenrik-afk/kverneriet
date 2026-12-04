#!/usr/bin/env python3
"""Book/take-away-modalen og bookingskjemaet, generert likt på alle sider (fra content/venues.json).
Bookingen skjer i modalen: velg restaurant → online booking (Zenchef, i en ramme inne i modalen) eller
større grupper (forespørsel) → sendt. Ingen lenker ut av modalen. Samme skjema brukes i #booking på
restaurantsidene. Kjør: python3 tools/build.py (eller python3 tools/modal.py for bare modalen)."""
import re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kv, i18n_gen as G
os.chdir(kv.ROOT)

# UI-tekster som hører til modalen/skjemaet (norsk + engelsk)
G.add('book.onlineIntro', 'Bord for inntil {n} personer booker du direkte her og får bekreftelse med en gang. Er dere flere, velg «Større grupper».', 'Tables for up to {n} guests are booked right here with instant confirmation. Larger parties: choose “Larger groups”.')
G.add('book.openWindow', 'Åpne online booking i eget vindu', 'Open online booking in a new window')
G.add('book.pickVenue', 'Velg restaurant over, så åpner bookingen her.', 'Choose a restaurant above and the booking opens here.')
G.add('book.pickVenueTa', 'Velg restaurant over for å se take-away-valgene.', 'Choose a restaurant above to see the take-away options.')
G.add('f.required', 'Felt merket med * må fylles ut.', 'Fields marked * are required.')
G.add('f.requiredTitle', 'Må fylles ut', 'Required')
G.add('f.packagePick', 'Velg matpakke', 'Choose a food package')
G.add('f.src.tiktok', 'TikTok', 'TikTok')
G.add('ta.eyebrow', 'Ta Kverneriet med hjem', 'Take Kverneriet home')
G.add('book.largeIntro', 'Grupper over 8 (7 i Tønsberg) sender en forespørsel og velger én matpakke for hele bordet. Vi svarer på e-post.', 'Groups larger than 8 (7 in Tønsberg) send a request and choose one food package for the whole table. We reply by e-mail.')
G.add('f.package', 'Matpakke', 'Food package')
G.add('f.pickTime', 'Velg tid', 'Choose a time')
G.add('f.under18TooMany', 'Kan ikke være flere enn totalt antall gjester.', 'Cannot be more than the total number of guests.')
# Antall gjester skrives inn som tall, bare sifre (Henrik 04.12.2026): totalt 1–999, under 18 år 0–999.
G.add('f.guestsRange', 'Skriv et tall fra 1 til 999.', 'Enter a number from 1 to 999.')
G.add('f.kidsRange', 'Skriv et tall fra 0 til 999.', 'Enter a number from 0 to 999.')
G.add('f.latestBeforeEarliest', 'Seneste start kan ikke være før tidligste start.', 'The latest start cannot be before the earliest start.')
# Lenken til selskapsmenyene under menyvalget, med Viktors egne ord (27.11.2026). Den åpner i ny fane,
# så det gjesten har fylt ut i skjemaet, blir stående.
# Når en knapp åpner online booking for en anledning (f.eks. julebord på /julebord/). Bookingen skjer i Zenchef,
# som siden ikke kan fylle ut, så gjesten bes skrive det i kommentarfeltet. {o} er anledningen (Henrik 01.12.2026).
G.add('book.occasionNote', 'Booker du for {o}? Skriv «{o}» i kommentarfeltet, så vet vi det.', 'Booking for {o}? Write “{o}” in the comment field so we know.')
G.add('book.packagesLink', 'Mer info om våre ulike selskapsmenyer', 'More about our set menus')
_BARN = kv.venues()['org']['packages']['kids']  # den billigste barnemenyen, fra Innstillinger → Selskap og pakker
# Viktors ordlyd (27.11.2026), med prisen fra Innstillinger, så den aldri står skrevet inn i en tekst
# Feltet «Gjester under 18 år» (name=kids) handler om alkohol, ikke om barnemenyen. Barnemenyen gjelder
# gjester under 12 og står i hintet under selskapsmenyen (Henrik 01.12.2026).
G.add('f.packageHint', f'Bordet velger én meny. Barnemeny fra {_BARN} kr for gjester under 12.', f'The table chooses one set menu. Kids menu from NOK {_BARN} for guests under 12.')
G.add('f.src.press', 'Avis eller anmeldelse', 'Newspaper or review')
G.add('f.src.other', 'Annet', 'Other')
G.add('f.submit', 'Send forespørsel', 'Send request')
G.add('book.sentBadge', 'Forespørsel klar', 'Request ready')
G.add('book.sentBadgeDirekte', 'Forespørsel sendt', 'Request sent')
G.add('book.sentBodyDirekte', 'Takk! Forespørselen er sendt til restauranten. Vi svarer på e-post, og bordet er bekreftet når du har fått svar fra oss.',
      'Thank you! Your request has been sent to the restaurant. We reply by e-mail, and the table is confirmed once you have our answer.')
G.add('book.sentBody', 'E-postprogrammet ditt åpner med forespørselen ferdig utfylt – trykk send. Vi svarer på e-post, og bordet er bekreftet når du har fått svar fra oss.', 'Your e-mail app opens with the request filled in – just press send. We reply by e-mail, and the table is confirmed once you have our answer.')
G.add('book.again', 'Send en ny forespørsel', 'Send another request')
G.add('foot.hours', 'Åpningstider', 'Opening hours')
G.add('a11y.skip', 'Hopp til innholdet', 'Skip to content')
G.add('menu.kidsPdf', 'Barnemenyen finnes også som utskriftsvennlig PDF.', 'The kids menu is also available as a printable PDF.')
G.add('f.consent', 'Forespørselen sendes som e-post til restauranten, som bruker navn, telefon og e-post til å svare deg og planlegge besøket. <a href="/personvern/" target="_blank">Les om personvern</a>.', 'The request is sent as an e-mail to the restaurant, which uses your name, phone and e-mail to reply to you and plan your visit. <a href="/personvern/" target="_blank">Read about privacy</a>.')
G.add('modal.pickupNote', 'I Tønsberg henter du selv – forhåndsbestill på OrderX.', 'In Tønsberg it is pick-up only – pre-order on OrderX.')
G.add('modal.note', 'Hjemlevering (Majorstua og Solli) kjøres av Wolt og Foodora og koster 15–20 % mer enn å hente selv. I Tønsberg henter du selv.', 'Delivery (Majorstua and Solli) is run by Wolt and Foodora and costs 15–20% more than pick-up. Tønsberg is pick-up only.')

V = kv.venues(); ORG = V['org']
VENUES = [(v['slug'], v['name']) for v in V['venues']]
ZENCHEF = 'https://bookings.zenchef.com/results?rid={rid}&lang=no'

def zenchef_url(slug): return ZENCHEF.format(rid=kv.venue(slug)['zenchef'])

def _kvarter():
    """Klokkeslett i kvarter fra det første kjøkkenet åpner til en time før det siste stenger (Viktor 01.12.2026:
    kvarterintervaller i stedet for minutter). En liste i stedet for type="time", fordi telefonene ikke følger step."""
    tider = [h for v in kv.venues()['venues'] for h in v['hours']['kitchen']]
    fra = min(int(h['opens'][:2]) * 60 + int(h['opens'][3:5]) for h in tider)
    til = max(int(h['closes'][:2]) * 60 + int(h['closes'][3:5]) for h in tider) - 60
    fra -= fra % 15
    return [f'{m // 60:02d}:{m % 60:02d}' for m in range(fra, til + 1, 15)]


def _tidsvalg(prefix, name):
    valg = ''.join(f'<option>{t}</option>' for t in _kvarter())
    return (f'<div class="select-wrap"><select id="{prefix}-lb-{name}" name="{name}" required>'
            f'<option value="" data-i18n="f.pickTime">Velg tid</option>{valg}</select></div>')


def req(prefix, name, key, label):
    """Label med synlig *-merke for obligatoriske felt. Stjernen ligger utenfor data-i18n-elementet,
    så språkbytte ikke spiser den (ønske fra Kverneriet 06.10.2026: vise hva som må fylles ut)."""
    return (f'<label class="field__label" for="{prefix}-lb-{name}">'
            f'<span data-i18n="{key}">{label}</span> '
            f'<abbr class="req" data-i18n-title="f.requiredTitle" title="Må fylles ut">*</abbr></label>')

def booking_form(prefix, with_venue_picker, venue=None):
    """prefix gir unike id-er per instans (modal vs. side). Hooks er klasser (.bk-*).
    data-zenchef-* på rota gir JS bookingadressen per restaurant; lenken er fallback uten JS.
    venue=None betyr at ingen restaurant er forvalgt – gjesten må velge selv (ønske fra
    Kverneriet 06.10.2026: «Gästen borde välja vilken restaurang själv»)."""
    picker = ''
    if with_venue_picker:
        picker = ('<div class="field"><span class="field__label" data-i18n="book.venue">Hvilken restaurant?</span>'
                  '<div class="seg seg--block bk-venue" role="group" aria-label="Restaurant">'
                  + ''.join(f'<button type="button" data-bvenue="{slug}"{" class=\"is-on\" aria-pressed=\"true\"" if slug and slug == venue else " aria-pressed=\"false\""}>{name}</button>' for slug, name in VENUES)
                  + '</div></div>')
    zc = ' '.join(f'data-zenchef-{v["slug"]}="{ZENCHEF.format(rid=v["zenchef"])}"' for v in V['venues'])
    thr = ' '.join(f'data-threshold-{v["slug"]}="{v["groupThreshold"]}"' for v in V['venues'])
    mail = ' '.join(f'data-email-{v["slug"]}="{v["email"]}"' for v in V['venues'])
    # Gruppeforespørselen sendes rett fra siden når funksjonen i AWS er satt opp (tools/aws/gruppeforesporsel).
    # Uten content/skjema.json åpner skjemaet e-postprogrammet som før.
    url = (kv.load_json('skjema.json', {}) or {}).get('gruppeforesporsel')
    mail += f' data-skjema="{kv.esc(url)}"' if url else ''
    return f'''<div class="bk{'' if venue else ' bk--novenue'}" data-venue="{venue or ''}" {zc} {thr} {mail}>
        {picker}
        <div class="seg seg--block bk-mode" role="group" aria-label="Bookingtype">
          <button type="button" class="is-on" aria-pressed="true" data-mode="online" data-i18n="book.online">Online booking</button>
          <button type="button" aria-pressed="false" data-mode="large" data-i18n="book.large">Større grupper</button>
        </div>
        <div class="bk-online stack-4" style="margin-top:var(--space-5)">
          <p class="bk-online__notat" hidden data-i18n="book.occasionNote">Booker du for {{o}}? Skriv «{{o}}» i kommentarfeltet, så vet vi det.</p>
          {f'<p class="bk-online__intro" data-i18n="book.onlineIntro" data-i18n-n="{kv.venue(venue)["groupThreshold"]}">Bord for inntil {kv.venue(venue)["groupThreshold"]} personer booker du direkte her og får bekreftelse med en gang. Er dere flere, velg «Større grupper».</p>' if venue else '<p class="bk-online__intro" data-i18n="book.pickVenue">Velg restaurant over, så åpner bookingen her.</p>'}
          <div class="bk-frame" aria-live="polite"></div>
          <p class="caption bk-zenchef-fallback"{'' if venue else ' hidden'}><a class="bk-zenchef-link" href="{zenchef_url(venue) if venue else ''}" target="_blank" rel="noopener" data-i18n="book.openWindow">Åpne online booking i eget vindu</a></p>
        </div>
        <form class="bk-large stack-4" style="margin-top:var(--space-5)" hidden>
          <p class="caption" data-i18n="book.largeIntro">Grupper over 8 (7 i Tønsberg) sender en forespørsel og velger én matpakke for hele bordet. Vi svarer på e-post.</p>
          <p class="caption bk-pick"{' hidden' if venue else ''} data-i18n="book.pickVenue">Velg restaurant over, så åpner bookingen her.</p>
          <p class="caption" data-i18n="f.required">Felt merket med * må fylles ut.</p>
          <div class="form-grid-2">
            <div class="field">{req(prefix, 'name', 'f.name', 'Fullt navn')}<input id="{prefix}-lb-name" name="name" type="text" required autocomplete="name"></div>
            <div class="field">{req(prefix, 'phone', 'f.phone', 'Telefonnummer')}<input id="{prefix}-lb-phone" name="phone" type="tel" required autocomplete="tel"></div>
          </div>
          <div class="field">{req(prefix, 'email', 'f.email', 'E-postadresse')}<input id="{prefix}-lb-email" name="email" type="email" required autocomplete="email"></div>
          <div class="form-grid-3">
            <div class="field">{req(prefix, 'date', 'f.date', 'Dato for besøket')}<input id="{prefix}-lb-date" name="date" type="date" required></div>
            <div class="field">{req(prefix, 'earliest', 'f.earliest', 'Tidligste start')}{_tidsvalg(prefix, 'earliest')}</div>
            <div class="field">{req(prefix, 'latest', 'f.latest', 'Seneste start')}{_tidsvalg(prefix, 'latest')}</div>
          </div>
          <div class="form-grid-2">
            <div class="field">{req(prefix, 'guests', 'f.guests', 'Totalt antall gjester')}<input id="{prefix}-lb-guests" name="guests" type="text" inputmode="numeric" pattern="[1-9][0-9]{{0,2}}" required autocomplete="off"></div>
            <div class="field"><label class="field__label" for="{prefix}-lb-package" data-i18n="f.package">Matpakke</label><div class="select-wrap"><select id="{prefix}-lb-package" name="package"><option value="" data-i18n="f.packagePick">Velg matpakke</option>{''.join(f'<option>{p["name"]} ({p["price"]} kr)</option>' for p in ORG['packages']['items'])}</select></div><span class="field__hint" data-i18n="f.packageHint">Bordet velger én meny. Barnemeny fra {ORG['packages']['kids']} kr for gjester under 12.</span><a class="field__hint field__lenke" href="/packages/" target="_blank" rel="noopener" data-track="booking:skjema:packages" data-i18n="book.packagesLink">Mer info om våre ulike selskapsmenyer</a></div>
          </div>
          <div class="form-grid-2">
            <div class="field">{req(prefix, 'kids', 'f.kids', 'Gjester under 18 år')}<input id="{prefix}-lb-kids" name="kids" type="text" inputmode="numeric" pattern="0|[1-9][0-9]{{0,2}}" value="0" required autocomplete="off"></div>
            <div class="field">{req(prefix, 'occasion', 'f.occasion', 'Hva er anledningen?')}<input id="{prefix}-lb-occasion" name="occasion" type="text" required></div>
          </div>
          <div class="bk-hp" aria-hidden="true"><label>Nettside <input name="nettside" type="text" tabindex="-1" autocomplete="off"></label></div>
          <div class="field"><label class="field__label" for="{prefix}-lb-request" data-i18n="f.request">Andre ønsker?</label><textarea id="{prefix}-lb-request" name="request" rows="3"></textarea></div>
          <div class="field"><label class="field__label" for="{prefix}-lb-source" data-i18n="f.source">Hvor hørte du om oss?</label><div class="select-wrap"><select id="{prefix}-lb-source" name="source">
            <option value="google" data-i18n="f.src.google">Google</option><option value="social" data-i18n="f.src.social">Instagram eller Facebook</option><option value="tiktok" data-i18n="f.src.tiktok">TikTok</option><option value="friends" data-i18n="f.src.friends">Anbefalt av venner</option><option value="walk" data-i18n="f.src.walk">Gikk forbi</option><option value="press" data-i18n="f.src.press">Avis eller anmeldelse</option><option value="other" data-i18n="f.src.other">Annet</option>
          </select></div></div>
          <label class="check"><input type="checkbox" name="consent" required><span><span data-i18n-html="f.consent">Forespørselen sendes som e-post til restauranten, som bruker navn, telefon og e-post til å svare deg og planlegge besøket. <a href="/personvern/" target="_blank">Les om personvern</a>.</span> <abbr class="req" data-i18n-title="f.requiredTitle" title="Må fylles ut">*</abbr></span></label>
          <label class="check"><input type="checkbox" name="newsletter"><span data-i18n="f.newsletter">Ja takk, send meg nyheter og tilbud på e-post og SMS. Kan avmeldes når som helst.</span></label>
          <button class="btn btn--primary btn--lg btn--block" type="submit"{' disabled' if not venue else ''} data-label="Send forespørsel" data-i18n="f.submit">Send forespørsel</button>
        </form>
        <div class="bk-sent stack-4" style="margin-top:var(--space-5)" hidden>
          <span class="badge" data-i18n="book.sentBadge">Forespørsel klar</span>
          <p style="color:var(--text-muted)"><span data-i18n="book.sentBody">E-postprogrammet ditt åpner med forespørselen ferdig utfylt – trykk send. Vi svarer på e-post, og bordet er bekreftet når du har fått svar fra oss.</span></p>
          <button class="btn btn--ghost btn--sm bk-again" type="button" data-i18n="book.again">Send en ny forespørsel</button>
        </div>
      </div>'''

def delivery_note(slug):
    """Påslagsnoten vises bare der det finnes hjemlevering."""
    c = kv.venue(slug)['channels']
    if c.get('wolt') or c.get('foodora'):
        return f'<p class="caption" data-i18n="modal.note">Hjemlevering kjøres av partnerne våre og koster {ORG["deliveryMarkup"]} mer enn å hente selv.</p>'
    return '<p class="caption" data-i18n="modal.pickupNote">I Tønsberg henter du selv – forhåndsbestill på OrderX.</p>'

def order_group(slug):
    v = kv.venue(slug); c = v['channels']
    links = [btn('btn--primary', c['pickup'], 'act.pickup', 'Hent selv', f'order:{slug}:pickup')]
    if c.get('wolt'): links.append(btn('btn--outline', c['wolt'], 'act.wolt', 'Wolt hjemlevering (+15\u2060-\u206020%)', f'order:{slug}:wolt'))
    if c.get('foodora'): links.append(btn('btn--outline', c['foodora'], 'act.foodora', 'Foodora hjemlevering (+15\u2060-\u206020%)', f'order:{slug}:foodora'))
    label = f'{v["name"]}, {v["city"]}' if v['city'] != v['name'] else v['name']
    return f'<div class="order-group" data-venue="{slug}"><div class="kv-eyebrow">{label}</div><div class="order-group__channels">{"".join(links)}</div></div>'

def btn(cls, href, key, text, track):
    utm = href + ('&' if '?' in href else '?') + f'utm_source=kverneriet.no&utm_medium=website&utm_campaign=takeaway&utm_content={track.split(":")[1]}-{track.split(":")[2]}' if 'orderx.eu' in href else href
    return f'<a class="btn {cls} btn--md btn--block" href="{utm}" target="_blank" rel="noopener" data-track="{track}" data-i18n="{key}">{text}</a>'

TA = ''.join(order_group(v['slug']) for v in V['venues'])

MODAL = f'''<!-- Book / take-away-modal (generert av tools/modal.py) -->
<div class="modal-root is-novenue" id="order-modal" role="dialog" aria-modal="true" aria-labelledby="order-title">
  <div class="modal-root__backdrop" data-order-close></div>
  <div class="modal modal--wide">
    <button class="icon-btn modal__close" type="button" data-order-close aria-label="Lukk">&times;</button>
    <p class="modal__title display-3" id="order-title">Book bord</p>
    <div class="field" style="margin-top:var(--space-5)"><span class="field__label" data-i18n="book.venue">Hvilken restaurant?</span>
      <div class="seg seg--block" id="modal-venue" role="group" aria-label="Restaurant">{''.join(f'<button type="button" data-mvenue="{s}" aria-pressed="false">{n}</button>' for s, n in VENUES)}</div>
    </div>
    <div class="seg seg--block" id="action-mode" role="group" aria-label="Book eller take-away" style="margin-top:var(--space-4)">
      <button type="button" class="is-on" aria-pressed="true" data-amode="book" data-i18n="act.book">Book bord</button>
      <button type="button" aria-pressed="false" data-amode="ta" data-i18n="act.takeaway">Take-away</button>
    </div>
    <div id="modal-book" style="margin-top:var(--space-5)">
      {booking_form('m', False)}
    </div>
    <div id="modal-ta" class="stack-6" style="margin-top:var(--space-6)" hidden>
      <span class="kv-eyebrow" data-i18n="ta.eyebrow">Ta Kverneriet med hjem</span>
      <p class="caption" id="modal-ta-pick" data-i18n="book.pickVenueTa">Velg restaurant over for å se take-away-valgene.</p>
      {TA}
      <p class="caption" data-i18n="modal.note">Hjemlevering (Majorstua og Solli) kjøres av Wolt og Foodora og koster {ORG['deliveryMarkup']} mer enn å hente selv. I Tønsberg henter du selv.</p>
    </div>
  </div>
</div>
'''

# Tåler ekstra klasser på rota (f.eks. is-novenue) og krever ikke at modalen ligger rett før </body>.
# Uten den toleransen sluttet bytte-regexen å matche, og hvert bygg la på en ny kopi (9 stk. i produksjon 20.10.2026).
MODAL_RE = re.compile(r'<!-- (?:Take-away-modal|Book / take-away-modal[^>]*) -->\n<div class="modal-root[^"]*" id="order-modal".*?\n  </div>\n</div>\n+', re.S)

def apply(html):
    """Setter inn modalen rett før </body>. Fjerner ALLE eksisterende først, så den aldri kan duplisere."""
    s2 = MODAL_RE.sub('', html)
    s2 = s2.replace('</body>', MODAL.rstrip('\n') + '\n\n</body>', 1)
    n = s2.count('id="order-modal"')
    if n != 1: raise SystemExit(f'modal: {n} modaler i resultatet, skal være 1')
    return s2

if __name__ == '__main__':
    for f in kv.all_files():
        if not os.path.exists(f): continue
        s = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(apply(s)); print(f, 'modal ok')
