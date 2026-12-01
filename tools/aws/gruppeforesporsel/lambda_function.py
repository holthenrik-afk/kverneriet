"""Gruppeforespørsel fra kverneriet.no (Viktor 01.12.2026: «Send forespørsel» skal sende, ikke åpne e-postprogrammet).

Tar imot skjemaet for større grupper som JSON og sender det som e-post til restauranten via Amazon SES, med gjestens
e-post som svaradresse, så restauranten svarer gjesten rett fra innboksen. Mottakeren velges her ut fra restauranten,
aldri fra det nettleseren sender, så funksjonen kan ikke brukes til å sende e-post til hvem som helst.

Ingen persondata logges: bare restaurant og utfall. Miljøvariabler (settes av deploy.sh):
  AVSENDER      f.eks. «Kverneriet nettside <ikke-svar@kverneriet.com>» (domenet må være verifisert i SES)
  MOTTAKERE     JSON, f.eks. {"majorstua": "book.major@kverneriet.com", ...}
  OPPRINNELSER  kommaseparert, f.eks. https://kverneriet.no,https://www.kverneriet.no
  KVITTERING    «1» sender en kort bekreftelse til gjesten (krever at SES-kontoen er ute av sandkassen)
"""
import json
import os
import re

import boto3

SES = boto3.client('sesv2')
MOTTAKERE = json.loads(os.environ.get('MOTTAKERE', '{}'))
AVSENDER = os.environ.get('AVSENDER', '')
OPPRINNELSER = {o.strip() for o in os.environ.get('OPPRINNELSER', '').split(',') if o.strip()}
KVITTERING = os.environ.get('KVITTERING') == '1'
STEDER = {'majorstua': 'Majorstua', 'solli': 'Solli', 'tonsberg': 'Tønsberg'}

# Felt i skjemaet: (navn, etikett i e-posten, obligatorisk, maks lengde)
FELT = [
    ('name', 'Navn', True, 120), ('phone', 'Telefon', True, 40), ('email', 'E-post', True, 200),
    ('date', 'Dato', True, 10), ('earliest', 'Tidligste start', True, 5), ('latest', 'Seneste start', True, 5),
    ('guests', 'Totalt antall gjester', True, 10), ('package', 'Selskapsmeny', False, 120), ('kids', 'Gjester under 18 år', True, 5),
    ('occasion', 'Anledning', True, 200), ('request', 'Andre ønsker', False, 2000), ('source', 'Hørte om oss', False, 60),
]
EPOST = re.compile(r'^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]{2,}$')
DATO = re.compile(r'^\d{4}-\d{2}-\d{2}$')
TID = re.compile(r'^\d{2}:\d{2}$')


def svar(status, kropp):
    # CORS-hodene settes av Function URL (deploy.sh). Her bare innholdet.
    return {'statusCode': status, 'headers': {'Content-Type': 'application/json'}, 'body': json.dumps(kropp, ensure_ascii=False)}


def logg(sted, utfall):
    print(json.dumps({'restaurant': sted, 'utfall': utfall}))


def rens(verdi, maks):
    verdi = str(verdi or '').replace('\r', ' ').strip()
    return verdi[:maks]


def lambda_handler(event, context):
    hoder = {k.lower(): v for k, v in (event.get('headers') or {}).items()}
    if (event.get('requestContext', {}).get('http', {}).get('method') or 'POST') != 'POST':
        return svar(405, {'ok': False, 'feil': 'metode'})
    if OPPRINNELSER and hoder.get('origin') not in OPPRINNELSER:
        logg('-', 'feil opprinnelse')
        return svar(403, {'ok': False, 'feil': 'opprinnelse'})
    try:
        kropp = event.get('body') or '{}'
        if event.get('isBase64Encoded'):
            import base64
            kropp = base64.b64decode(kropp).decode('utf-8')
        data = json.loads(kropp)
    except (ValueError, TypeError):
        return svar(400, {'ok': False, 'feil': 'format'})

    # Enkel robotsperre: et skjult felt som mennesker ikke fyller ut, og minst 3 sekunder fra skjemaet ble åpnet.
    # Tiden måles i nettleseren (ms), så en feil klokke hos gjesten ikke stopper forespørselen.
    if data.get('nettside') or (isinstance(data.get('ms'), (int, float)) and 0 <= data['ms'] < 3000):
        logg(data.get('venue', '-'), 'robot')
        return svar(200, {'ok': True})

    sted = data.get('venue')
    til = MOTTAKERE.get(sted)
    if not til:
        return svar(400, {'ok': False, 'feil': 'restaurant'})
    if not data.get('consent'):
        return svar(400, {'ok': False, 'feil': 'samtykke'})
    verdier = {}
    for navn, _, obligatorisk, maks in FELT:
        verdier[navn] = rens(data.get(navn), maks)
        if obligatorisk and not verdier[navn]:
            return svar(400, {'ok': False, 'feil': f'mangler {navn}'})
    if not EPOST.match(verdier['email']) or not DATO.match(verdier['date']) \
            or not TID.match(verdier['earliest']) or not TID.match(verdier['latest']):
        return svar(400, {'ok': False, 'feil': 'ugyldig'})

    linjer = [f'Gruppeforespørsel – Kverneriet {STEDER.get(sted, sted)}', '']
    linjer += [f'{etikett}: {verdier[navn] or "–"}' for navn, etikett, _, _ in FELT]
    linjer += [f'Nyhetsbrev: {"ja" if data.get("newsletter") else "nei"}', '',
               f'Sendt fra {rens(data.get("page"), 200) or "kverneriet.no"}. Svar på denne e-posten, så går svaret til gjesten.']
    emne = f'Gruppeforespørsel {verdier["date"]} – {verdier["guests"]} gjester – {verdier["name"]}'
    try:
        SES.send_email(
            FromEmailAddress=AVSENDER, Destination={'ToAddresses': [til]}, ReplyToAddresses=[verdier['email']],
            Content={'Simple': {'Subject': {'Data': emne, 'Charset': 'UTF-8'}, 'Body': {'Text': {'Data': '\n'.join(linjer), 'Charset': 'UTF-8'}}}},
        )
    except Exception as feil:  # noqa: BLE001 – nettleseren faller tilbake til e-postprogrammet
        logg(sted, f'ses-feil {type(feil).__name__}')
        return svar(502, {'ok': False, 'feil': 'sending'})

    if KVITTERING:
        try:
            SES.send_email(
                FromEmailAddress=AVSENDER, Destination={'ToAddresses': [verdier['email']]}, ReplyToAddresses=[til],
                Content={'Simple': {'Subject': {'Data': f'Vi har fått forespørselen din – Kverneriet {STEDER.get(sted, sted)}', 'Charset': 'UTF-8'},
                                    'Body': {'Text': {'Data': (f'Hei {verdier["name"]},\n\nTakk! Vi har fått forespørselen din for {verdier["guests"]} gjester '
                                                               f'{verdier["date"]}. Vi svarer på e-post, og bordet er bekreftet når du har fått svar fra oss.\n\n'
                                                               f'Hilsen Kverneriet {STEDER.get(sted, sted)}'), 'Charset': 'UTF-8'}}}},
            )
        except Exception as feil:  # noqa: BLE001 – forespørselen er sendt, kvitteringen er bare en bonus
            logg(sted, f'kvittering-feil {type(feil).__name__}')

    logg(sted, 'sendt')
    return svar(200, {'ok': True})
