"""Titler, beskrivelser og delingsbilde per side – én kilde for <head> (seo-head.py) og for generatorene.
Grenser: tittel ≤ 60 tegn, beskrivelse ≤ 155 tegn (sjekkes ved bygging). Alle på norsk med «burger» + sted."""

PAGES = {
 'index': dict(
    title='Kverneriet – burgerrestaurant i Oslo og Tønsberg',
    desc='Burgere av kjøtt vi kverner selv, fries som tar tre dager. 6 av 6 i Dagbladet. Majorstua og Solli i Oslo, og Tønsberg. Book bord eller ta med.',
    img='/assets/img/index-hero.jpg'),
 'majorstua': dict(
    title='Kverneriet Majorstua – burger på Majorstuen, Oslo',
    desc='Burgerrestaurant i Kirkeveien 64B på Majorstuen. 5 av 6 i Finansavisen og VG. Lunsj tir–fre fra 11, kjøkken til 22, bar til 23. Book bord eller hent selv.',
    img='/assets/img/majorstua-hero.jpg'),
 'solli': dict(
    title='Kverneriet Solli – burger ved Solli plass, Oslo',
    desc='Burgerrestaurant og cocktailbar i Henrik Ibsens gate 100 ved Solli plass. 6 av 6 i Dagbladet. Lunsj tir–fre fra 11.30. Book bord, Wolt eller Foodora.',
    img='/assets/img/solli-hero.jpg'),
 'tonsberg': dict(
    title='Kverneriet Tønsberg – burger på Kaldnes brygge',
    desc='Burgerrestaurant på Kaldnes brygge i Tønsberg, Rambergveien 15, siden 2013. Kjøtt vi kverner selv, fries som tar tre dager, uteservering ved kanalen.',
    img='/assets/img/tonsberg-hero.jpg'),
 'meny': dict(
    title='Meny – burgere, fries og milkshake | Kverneriet',
    desc='Menyene på Majorstua, Solli og i Tønsberg: burgere av kjøtt vi kverner selv, trippelkokte fries, hot wings, soft serve og milkshakes. Priser og allergener.',
    img='/assets/img/trio-majorstua.jpg'),
 'majorstua-menu': dict(
    title='Meny Kverneriet Majorstua – burgere, fries og milkshake',
    desc='Menyen på Kverneriet Majorstua med priser og allergener: burgere med 150 g kjøtt vi kverner selv, trippelkokte fries, hot wings, soft serve og milkshakes.',
    img='/assets/img/trio-majorstua.jpg'),
 'solli-menu': dict(
    title='Meny Kverneriet Solli – burgere, fries og milkshake',
    desc='Menyen på Kverneriet Solli med priser og allergener: burgere med 150 g kjøtt vi kverner selv, trippelkokte fries, hot wings, soft serve og milkshakes.',
    img='/assets/img/meny-solli.jpg'),
 'tonsberg-menu': dict(
    title='Meny Kverneriet Tønsberg – burgere, fries og milkshake',
    desc='Menyen på Kverneriet Tønsberg med priser og allergener: burgere med 150 g kjøtt vi kverner selv, trippelkokte fries, salater, soft serve og milkshakes.',
    img='/assets/img/meny-tonsberg.jpg'),
 'takeaway': dict(
    title='Take-away burger i Oslo og Tønsberg – Kverneriet',
    desc='Oslos beste take-away-burger ifølge Finansavisen, 6 av 6 i Dagbladet. Hent selv på Majorstua, Solli eller i Tønsberg, eller få levert med Wolt og Foodora.',
    img='/assets/img/ta-hero.jpg'),
 'om': dict(
    title='Om Kverneriet – burger fra Tønsberg siden 2013',
    desc='Kverneriet startet i Tønsberg i 2013. Vi kverner kjøttet selv, baker brødene ferske og bruker tre dager på friesene. Tre restauranter i Oslo og Tønsberg.',
    # Ikke majorstua-about.jpg: den har Aperol- og Fernet-Branca-plakater i bildet,
    # og dette blir og:image når siden deles.
    img='/assets/img/hero-julebord.jpg'),
 'sporsmal': dict(
    title='Spørsmål og svar | Kverneriet',
    desc='Booking, grupper, allergier, glutenfritt, hunder, uteservering og take-away. Svar på det gjestene spør oss om på Majorstua, Solli og i Tønsberg.',
    img='/assets/img/trio-majorstua.jpg'),
 'maten': dict(
    title='Maten hos Kverneriet – slik lager vi burgerne',
    desc='Vi kverner kjøttet selv, bruker tre dager på friesene og lager softisen av Jersey-melk. Slik jobber vi på kjøkkenet på Majorstua, Solli og i Tønsberg.',
    img='/assets/img/folk-kokk.jpg'),
 'kontakt': dict(
    title='Kontakt Kverneriet – Majorstua, Solli og Tønsberg',
    desc='Adresse, telefon og e-post til Kverneriet Majorstua, Solli og Tønsberg. Book bord online, send forespørsel om selskap eller julebord, eller ring oss.',
    img='/assets/img/trio-majorstua.jpg'),
 'apningstider': dict(
    title='Åpningstider – Kverneriet Majorstua, Solli og Tønsberg',
    desc='Når kjøkkenet og baren er åpne på Kverneriet Majorstua, Solli og i Tønsberg. Lunsjtider og endrede åpningstider i jul og høytider.',
    img='/assets/img/trio-majorstua.jpg'),
 'packages': dict(
    title='Selskapsmenyer for grupper – Kverneriet Oslo og Tønsberg',
    desc='Selskapsmenyer for grupper på Kverneriet: en burger til hver og fries, dipper og forretter til deling. Majorstua og Solli i Oslo, og Tønsberg.',
    img='/assets/img/hero-grupper.jpg'),
 'personvern': dict(
    title='Personvern og informasjonskapsler | Kverneriet',
    desc='Hvilke opplysninger Kverneriet samler inn på nettsiden, ved booking og i nyhetsbrevet, hvilke informasjonskapsler vi bruker og hvilke rettigheter du har.',
    img='/assets/img/trio-majorstua.jpg'),
 'lunsj': dict(
    title='Burgerlunsj på Majorstuen, Solli og i Tønsberg – Kverneriet',
    desc='Lunsj med burger: kjøkkenet åpner 11 på Majorstua, 11.30 på Solli og 12 tor–søn i Tønsberg. Kjøtt vi kverner selv, fries som tar tre dager. Book bord.',
    img='/assets/img/tonsberg-about.jpg'),
 'julebord': dict(
    title='Julebord med burgere i Oslo og Tønsberg – Kverneriet',
    desc='Julebord uten ribbe: matpakker fra 429 kr per person for grupper over 8 (7 i Tønsberg) på Majorstua, Solli og i Tønsberg. Send forespørsel til oss.',
    img='/assets/img/solli-hero.jpg'),
 'selskap': dict(
    title='Selskap og gruppebooking – burger i Oslo og Tønsberg',
    desc='Bursdag, firmafest eller vennegjeng? Grupper over 8 (7 i Tønsberg) velger matpakke fra 429 kr på Majorstua, Solli eller i Tønsberg. Send forespørsel.',
    img='/assets/img/tonsberg-hero.jpg'),
 'middag': dict(
    title='Middag i Oslo og Tønsberg – burger og bar | Kverneriet',
    desc='Middag hos Kverneriet: håndlagde burgere, ferske brød og trippelkokte fries på Majorstua, Solli plass og i Tønsberg. Fra to til tjue rundt bordet.',
    img='/assets/img/ln-hero.jpg'),
 'cocktails': dict(
    title='Cocktails i Oslo – bar på Majorstua og Solli | Kverneriet',
    desc='Cocktails laget med samme detaljfokus som burgerne. Bar på alle tre restaurantene, stort vinkart, øl fra tappen og et bredt alkoholfritt utvalg.',
    img='/assets/img/hero-cocktails.jpg'),
 'fries': dict(
    title='Tre dagers fries – håndlagde pommes frites | Kverneriet',
    desc='Friesene våre tar tre dager: kokes, kjøles og frityrstekes når du bestiller. Naturlig glutenfrie. Majorstua, Solli plass og Tønsberg.',
    img='/assets/img/craft-fries.jpg'),
 'soft-serve': dict(
    title='Soft serve av Jersey-melk – dessert | Kverneriet',
    desc='Soft Serve Deluxe lages på 100 % Jersey-melk fra Jerseymeieriet. Rikere og mer kremet enn vanlig softis. Også som milkshake. Oslo og Tønsberg.',
    img='/assets/img/hero-softserve.jpg'),
 'late-night': dict(
    title='Late night burger i Oslo – åpent til sent | Kverneriet',
    desc='Spise sent i Oslo? Kjøkkenet på Majorstua og Solli serverer hele menyen utover kvelden, og baren holder åpent lenger. Drop-in.',
    img='/assets/img/ln-hero.jpg'),
}

def _overrides():
    import kv, site_images
    for v in kv.venues()['venues']:
        if v.get('seo'):
            PAGES[v['slug']]['title'] = v['seo'].get('title') or PAGES[v['slug']]['title']
            PAGES[v['slug']]['desc'] = v['seo'].get('desc') or PAGES[v['slug']]['desc']
        if v.get('copy', {}).get('heroImg', {}).get('url'): PAGES[v['slug']]['img'] = v['copy']['heroImg']['url']
    for l in kv.landing():
        if l.get('seoTitle'): PAGES[l['slug']]['title'] = l['seoTitle']
        if l.get('seoDescription'): PAGES[l['slug']]['desc'] = l['seoDescription']
        if l.get('img'): PAGES[l['slug']]['img'] = l['img']
        PAGES[l['slug']]['img'] = site_images.src(f"side.{l['slug']}.topp", PAGES[l['slug']]['img'])
    PAGES['takeaway']['img'] = site_images.src('takeaway.topp', PAGES['takeaway']['img'])
_overrides()

def check():
    for k, p in PAGES.items():
        assert len(p['title']) <= 60, f'{k}: tittel {len(p["title"])} tegn'
        assert len(p['desc']) <= 155, f'{k}: beskrivelse {len(p["desc"])} tegn'
check()
