# Kverneriet — nettside

High-end statisk nettside for Kverneriet, bygget på «Kverneriet Design System» (tokens, fonter og logo ligger i `tokens/` og `assets/`, kopiert fra designsystem-zip-en). Alt innhold er norsk som standard med engelsk via språkvelgeren.

## Bygg og kjør

```bash
python3 tools/build.py
python3 -m http.server 4173
```

`tools/build.py` genererer alle sider fra innholdslaget og skriver `<head>`, sitemap, llms.txt, robots, `_redirects`, responsive bilder, én CSS-fil (`kverneriet.css`) og cache-versjoner. Kjør den etter **enhver** endring i `content/`, `tools/`, `site.css` eller `site.js`. Sidene `index.html` og `takeaway/index.html` er håndskrevne, men header/footer/modal/FAQ/om-tekst settes inn av bygget.

## URL-struktur (samme som kverneriet.com i dag)

| Adresse | Fil | Kilde |
| --- | --- | --- |
| `/` | `index.html` | håndskrevet + `tools/build.py` |
| `/majorstua/`, `/solli/`, `/tonsberg/` | `<slug>/index.html` | `tools/build_venue.py` fra `content/venues.json` |
| `/majorstua/menu/`, `/solli/menu/`, `/tonsberg/menu/` | `<slug>/menu/index.html` | `tools/build_menu.py` fra `content/menus.js` (forhåndsrendret meny) |
| `/meny/` | `meny/index.html` | `tools/build_menu.py` (velg restaurant) |
| `/takeaway/` | `takeaway/index.html` | håndskrevet + `tools/build.py` |
| `/lunsj/`, `/middag/`, `/julebord/`, `/selskap/`, `/cocktails/`, `/late-night/` | `<slug>/index.html` | `tools/build_landing.py` |
| `/blogg/`, `/blogg/<slug>/` | `blogg/…/index.html` | `tools/build_blog.py` fra Sanity («Blogginnlegg») |
| `/apningstider/` | `apningstider/index.html` | `tools/build_info.py` fra `content/venues.json` (alle åpningstidene samlet, lenket fra lunsj, middag, bar, late night og bunnlinjen) |
| `/packages/` | `packages/index.html` | `tools/build_info.py`, selskapsmenyene fra dokumentet «Selskapsmenyer (/packages/)» (fra 02.12.2026, før det Innstillinger → Selskap og pakker; var viderekobling til `/selskap/` før 24.11.2026) |

Strukturen ble lagt om 16.09.2026 for at ingen adresser kverneriet.com rangerer på i dag (`/majorstua/`, `/solli/menu/` osv.) skal gå tapt ved lansering. Gamle adresser (`.html`, `/giftcard/`) viderekobles på to måter: `_redirects` for Netlify/Cloudflare Pages, og HTML-stubber med meta refresh + canonical for GitHub Pages og andre verter uten viderekobling på serveren. Begge genereres fra samme tabell i `tools/seo_head.py`.

## Hosting på GitHub Pages

Repoet er klart for GitHub Pages: `.nojekyll` (ingen Jekyll-behandling), `CNAME` (kverneriet.com), `404.html`, HTML-stubber på de gamle adressene (`majorstua.html`, `/giftcard/` …) og en workflow i `.github/workflows/pages.yml` som publiserer alt unntatt `tools/` og README ved hvert push til `main`.

1. Lag et tomt repo på GitHub (privat eller offentlig) og push:
   ```bash
   git remote add origin git@github.com:<bruker>/kverneriet-site.git
   git push -u origin main
   ```
2. I repoet: **Settings → Pages → Build and deployment → Source: GitHub Actions**. Workflowen kjører ved neste push (eller «Run workflow»).
3. Siden bruker rot-relative stier (`/assets/…`). Workflowen kjører `tools/rebase.py` med `base_path` fra `actions/configure-pages`, så den virker både som forhåndsvisning på `<bruker>.github.io/kverneriet/` og på roten av kverneriet.com når domenet er satt.
4. **Domene:** i **Settings → Pages → Custom domain** skriv `kverneriet.com`. Hos domeneleverandøren: fire A-poster for `kverneriet.com` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`, og en CNAME for `www` → `<bruker>.github.io`. Huk av «Enforce HTTPS» når DNS har slått gjennom.
5. Etter lansering: meld inn `https://kverneriet.com/sitemap.xml` i Search Console og test en restaurantside på search.google.com/test/rich-results.

Bygg og sjekk lokalt før push (`python3 tools/build.py`). Actions henter innholdet fra Sanity og bygger på nytt før publisering. Filer over 100 MB avvises av GitHub; de største her er PDF-ene på ~4 MB.

## Sanity (kunden redigerer selv)

Innholdet redigeres i **https://kverneriet.sanity.studio** (Sanity-prosjekt `u0hod2sg`, datasett `production`, kildekode i `studio-kverneriet/`). Typene er på norsk: Restauranter, Menyer, Blogg, Presseomtaler, Spørsmål og svar, Landingssider og Innstillinger.

Slik henger det sammen:

1. Redaktøren trykker **Publish** i Studio.
2. `tools/fetch_sanity.py` henter innholdet (offentlig lesetilgang, ingen nøkkel) og skriver `content/venues.json`, `content/menus.js`, `content/press.json`, `content/landing.json`, `content/site-copy.json`, `content/blog.json`, `content/private-rooms.json`, `content/site-images.json`, `content/about.json`, `content/maten.json` og `content/site-texts.json`.
3. `tools/build.py` bygger sidene som før. Bilder lastet opp i Sanity serveres fra Sanitys CDN med `srcset` (`?w=…&auto=format`), lokale bilder går gjennom `tools/images.py` som før.
4. GitHub Actions kjører 2–3 når noe publiseres i Sanity (webhook, se under), ved push til `main` og manuelt (`gh workflow run pages.yml`). Fast tid (`schedule`) er bare en reserve: GitHub kjører den i praksis hver 4.–10. time, ikke hvert 10. minutt som det står.

**Webhook fra Sanity** (satt opp 17.11.2026 som «GitHub-bygg», testet: bygget starter 2–3 sekunder etter Publish). Gjør at endringer Kverneriet publiserer, ligger ute etter 1–2 minutter. Nettleseren kan vise den gamle siden i opptil 10 minutter til (GitHub Pages sender `max-age=600`), så last siden på nytt hvis noe mangler. Uten webhooken venter endringene på reservekjøringen, som kan gå 4–10 timer imellom.

Webhooken starter `workflow_dispatch` på `pages.yml`. Det krever et token som bare kan starte kjøringer og ikke kan endre koden, i motsetning til `repository_dispatch`, som krever skrivetilgang til innholdet i repoet.

1. **Token på GitHub** (fine-grained): https://github.com/settings/personal-access-tokens/new?name=Sanity+webhook+kverneriet&target_name=holthenrik-afk&expires_in=none&actions=write. Under Repository access velger du «Only select repositories» og `holthenrik-afk/kverneriet`. Tilgangen skal være Actions: Read and write (Metadata: Read-only kommer automatisk), og ingenting annet. Tokenet vises bare én gang. Det skal bare inn i Sanity, aldri i filer, kode eller chat.
2. **Webhook i Sanity:** sanity.io/manage → prosjektet Kverneriet (`u0hod2sg`) → API → Webhooks → Create webhook:
   - Name: `GitHub-bygg`
   - URL: `https://api.github.com/repos/holthenrik-afk/kverneriet/actions/workflows/pages.yml/dispatches`
   - Dataset: `production`
   - Trigger on: Create, Update og Delete
   - Filter: `_type in ["siteSettings", "frontCarousels", "venue", "menu", "pressItem", "landingPage", "post", "faqItem"] || (_type == "siteText" && delta::changedAny((no, en))) || (_type == "siteImage" && delta::changedAny((photo))) || _type in ["menuPdfs", "privateRooms", "aboutPage", "packagesPage", "matenPage"]`
   - Projection: `{"ref": "main"}` (blir selve body-en i kallet)
   - Status: Enabled. HTTP method: POST.
   - HTTP headers: `Authorization` = `Bearer <tokenet>` og `Accept` = `application/vnd.github+json`
   - Drafts og Versions: av. Secret: tom. API version: standard.
3. **Test:** endre en tekst i Studio og trykk Publish. Innen et halvt minutt skal det komme en ny kjøring (`workflow_dispatch`) i Actions, og webhookens «Attempts log» i sanity.io/manage skal vise 204 eller 200.

Filteret har to formål. Bildeopplastinger og systemdokumenter starter ikke bygg. «Tekster på nettsiden» starter bare bygg når `no` eller `en` endres, så `sync-tekster.ts`, som skriver alle de rundt 500 tekstdokumentene, ikke sender hundrevis av kall. Får `fetch_sanity.py` en ny dokumenttype, må den også inn i filteret. Skal du kjøre andre skript som endrer mange dokumenter, bør du skru av webhooken (Status) så lenge.

Sanity prøver ikke på nytt når GitHub svarer med en 4xx-feil. Er tokenet slettet, utløpt eller har feil tilgang (401, 403 eller 404), forsvinner kallene uten varsel, og nettsiden blir oppdatert bare av reservekjøringen. Ser du det i «Attempts log», lager du et nytt token og limer det inn i headeren.

**Gi kunden tilgang:** sanity.io/manage → prosjektet → Members → inviter e-post med rollen Editor. De logger inn på kverneriet.sanity.studio med Google eller e-post.

**Tekster på nettsiden.** Knapper, titler og annet som ikke har eget felt i Sanity, endres under «Tekster på nettsiden» i Studio. Ett dokument per tekst, og tomt felt betyr standardteksten fra koden. `fetch_sanity.py` skriver endringene til `content/site-texts.json`, og `tools/site_texts.py` legger dem oppå sist i bygget. Har det kommet nye eller endrede tekster: `python3 tools/sanity_tekster.py`, deretter `npx sanity exec scripts/sync-tekster.ts --with-user-token` fra `studio-kverneriet/` (prøv først med `TORR=1` foran). Skriptet oppdaterer «Teksten i dag» og plasseringen, rører aldri det Kverneriet har skrevet, og rydder bort tekster som ikke lenger brukes.

**Endret tekst lokalt?** `python3 tools/sanity_push.py` skyver tekstfeltene i `content/site-copy.json` og `content/venues.json` opp til Sanity uten å røre bildene. Motsatt vei går `tools/fetch_sanity.py`. Sanity er kilden, så push før du henter.

**Lokalt:** `cd studio-kverneriet && npm run dev` åpner Studio på localhost:3333. `npx sanity deploy` publiserer ny Studio-versjon (etter endringer i `schemaTypes/`). Første innlasting av dagens innhold ble gjort med `tools/sanity_seed.py` + `sanity dataset import` (21.09.2026); scriptet kan kjøres igjen med `--replace` for å nullstille.

**Karusellene på forsiden:** kortene i begge karusellene redigeres i Studio under «Karusellene på forsiden» (dokumentet `frontCarousels`): bilde, stikkord, overskrift, tekst, lenketekst og hva kortet gjør (booking, take-away, drikke- eller barnemenyene, en side eller en annen lenke). Rekkefølgen i listen er rekkefølgen på siden. Er listene tomme i Sanity, brukes `storyCards` og `occasionCards` i `content/site-copy.json`. Første innlegging gjøres med `npx sanity exec scripts/karuseller.ts --with-user-token` (stopper hvis dokumentet finnes). Tekstene på kortene står ikke under «Tekster på nettsiden», og `tools/site_texts.py` hopper over nøklene `story.*` og `occ.*`.

**Bilder på nettsiden** (26.11.2026): alle bildene som står i koden, kan byttes i Studio under «Bilder på nettsiden», ett dokument per bilde, sortert på Forsiden, Take-away, Landingssidene, Restaurantsidene og Om Kverneriet. Bildene med egen plass fra før (karusellene, restaurantenes toppbilde, om-bilde, galleri og menybilde, presseomtalene og blogginnleggene) ligger der de lå, og listen har snarveier til dem. Hvert bilde i malene har `data-bilde="<nøkkel>"`, og listen over plassene står i `tools/site_images.py`. Dokumentene ble laget med bildet som sto der, og så lenge det er urørt, bruker nettsiden filen i `assets/img` som før. Bytter Viktor bildet, endrer alt-teksten eller drar hotspoten, skriver `fetch_sanity.py` det til `content/site-images.json`, og `images.py` setter det inn med srcset fra Sanitys CDN. Fjerner han bildet, kommer det fra koden tilbake. Nytt bilde: legg `data-bilde` på `<img>`, legg plassen inn i `PLASSER` og kjør `npx sanity exec scripts/bilder.ts --with-user-token` fra `studio-kverneriet/`. Skriptet lager bare dokumenter som mangler, og rører aldri bildet Viktor har valgt. Toppbildefeltet på landingssidene er skjult, siden toppbildene byttes her. Videoene og plakaten til forsidevideoen er ikke med.

**Om oss og /packages/** (Viktor 02.12.2026): /om/ bygges av dokumentet «Om oss (/om/)» (`aboutPage`): tittel, ingress og kapitler med overskrift, tekst og bilde. `fetch_sanity.py` skriver det til `content/about.json`, og `build_about()` i `tools/build.py` lager én rad per kapittel med bildet ved siden av teksten, annenhver side, og bildet står stille mens man leser på stor skjerm. Tom linje i teksten gir nytt avsnitt, og `*stjerner*` gir fet skrift. Engelsk tekst må ha like mange avsnitt som den norske, ellers står den samlet i første avsnitt. Tekstnøklene (`om.title`, `om.lede`, `omk.*`) er holdt utenfor «Tekster på nettsiden», så det bare finnes ett sted å endre dem. Mangler dokumentet, bygges siden av de gamle avsnittene i Innstillinger. Selskapsmenyene, barnemenyprisen og regelen for selskap ligger i dokumentet «Selskapsmenyer (/packages/)» (`packagesPage`), og feltene i Innstillinger er skjult. Begge står på toppnivå i Studio, under Landingssider og under Tekster på nettsiden. Innholdet ble flyttet med `scripts/om-oss-02-12.ts`. Samme dag fikk /maten/ dokumentet «Maten (/maten/)» (`matenPage`): liten linje, tittel, ingress og kort med stikkord, tittel, tekst, bilde og valgfri lenke. `fetch_sanity.py` skriver det til `content/maten.json`, og `matkort()` i `tools/build_info.py` gir kortene til /maten/ og til de tre faktaene på forsiden (de tre første kortene). Før lå tekst og bilde i Innstillinger → Slik jobber vi (`craftItems`, nå skjult), titlene og stikkordene under Tekster på nettsiden (`home.craft.*`) og stikkordene og lenkene i koden (`CRAFT_STIKKORD`, `CRAFT_LENKE`, brukes bare uten dokumentet). Nøklene `mat.*` holdes utenfor Tekster på nettsiden. Flyttet med `scripts/maten-02-12.ts`.

**Gruppeforespørselen** (Viktor 01.12.2026): skjemaet for større grupper sender forespørselen rett til restauranten når `content/skjema.json` har adressen til funksjonen i AWS (`{"gruppeforesporsel": "https://…lambda-url.eu-north-1.on.aws/"}`). Uten den filen åpner skjemaet e-postprogrammet som før, og går sendingen feil, faller det tilbake til e-postprogrammet. Funksjonen ligger i `tools/aws/gruppeforesporsel/` (Lambda i Kverneriets AWS-konto, eu-north-1). Den velger mottaker selv ut fra restauranten (book.major@, book.solli@, book.tbg@kverneriet.com), setter gjesten som svaradresse og logger ingen persondata. Den sender fra ikke-svar@kverneriet.com via Amazon SES, og kverneriet.com er verifisert med DKIM, fordi DMARC er streng (p=quarantine, adkim=s). Sett opp eller oppdater med `AWS_PROFILE=kverneriet bash tools/aws/gruppeforesporsel/deploy.sh` (`TORR=1` viser bare hva som ville skjedd). Skriptet skriver `content/skjema.json`, som så committes. Personvernsiden får avsnittet om Amazon SES når filen finnes. Alle felt unntatt «Selskapsmeny», «Andre ønsker» og «Hvor hørte du om oss?» er obligatoriske (selskapsmenyen ble valgfri 01.12.2026), og tidene velges i kvarter fra kjøkkenet åpner til en time før det stenger.

**Drikke- og barnemenyene:** PDF-ene lastes opp på hver restaurant under «Drikkemeny og barnemeny». De står på restaurantsiden, menysiden og på `/meny/#drikkemeny` og `/meny/#barnemeny`.

**Bloggen:** innlegg av typen «Blogginnlegg» bygges til `/blogg/` og `/blogg/<slug>/` med BlogPosting-markup. Lenken «Blogg» i meny og footer vises først når det finnes minst ett publisert innlegg.

## Innholdslaget («CMS»)

- **`content/venues.json`** – skrives av `fetch_sanity.py` (rediger i Sanity, ikke her). Én kilde for restaurantfakta: adresse, telefon, e-post, geo, kart-lenker, Facebook, Zenchef-id, kjøkken- og bartider, lunsjtider, bestillingskanaler, PDF-menyer, matpakker og priser. Brukes av restaurantsidene, footeren (NAP på alle sider), landingssidene, FAQ, JSON-LD og llms.txt. Hentet fra kverneriet.com 16.09.2026.
- **`content/menus.js`** – menyene, skrives av `fetch_sanity.py` fra Sanity (opprinnelig importert ordrett fra kverneriet.com med `tools/import-menus.py`). Allergen-nøkkelen leses fra kjøkkenets egne koder (SN = sennep, SY = soya, S = sulfitt, SD = skalldyr osv.).
- **`content/i18n.js`** – håndskrevne UI-tekster (no + en). **`content/i18n-gen.js`** genereres av bygget (om-tekster, FAQ, åpningstider, skjema-tekster) – ikke rediger den.
- **`tools/pages.py`** – titler, meta-beskrivelser og delingsbilde per side (tittel ≤ 60, beskrivelse ≤ 155 tegn, sjekkes ved bygging).
- **`content/press.json`** – presseomtalene (fra Sanity); `tools/media.py` lager kort, logostripe og Review/NewsArticle i JSON-LD fra samme liste. `content/landing.json` og `content/site-copy.json` – tekstene på landingssidene og forsiden, også fra Sanity.

## Booking

«Book bord» åpner modalen på alle sider. Øverst velger du restaurant; valget styrer både booking og take-away-fanen. **Online booking** viser Kverneriets Zenchef-widget (samme løsning som kverneriet.com bruker i dag, restaurant-id i `venues.json`) i en ramme inne i modalen – ekte booking med bekreftelse, uten å forlate siden. **Større grupper** (over 8, 7 i Tønsberg) fyller ut forespørselen; siden nettstedet er statisk uten backend, åpnes e-postprogrammet med forespørselen ferdig utfylt til restaurantens bookingadresse (`book.major@`, `book.solli@`, `book.tbg@`). Skal forespørselen gå rett til et system, bytt `mailto:`-delen i `site.js` (`wireBooking`) mot et POST-kall. Hver restaurantside har samme skjema i `#booking`, med en vanlig lenke til Zenchef som fallback uten JavaScript.

## SEO og AEO (svarmotorer)

Gjennomgått 16.09.2026 (152 agenter, 113 funn verifisert). Det som er på plass:

- **Adresser bevart** fra dagens kverneriet.com, `_redirects` for resten, `sitemap.xml` generert fra sideregisteret.
- **Menyen ligger i HTML-en** (ikke bare JavaScript) på egne adresser per restaurant, med priser, allergener og Menu-markup. `meny.js` er kun en reserve.
- **Restaurant-JSON-LD** per restaurant med adresse, geo, kart, E.164-telefon, åpningstider (åpner med kjøkkenet, stenger med baren; endrede åpningstider som jul og påske med validFrom/validThrough, stengt som 00:00–00:00), ReserveAction mot Zenchef, hasMenu, sameAs (Facebook, Wolt, Foodora) og presseomtaler – nøyaktig de som vises på siden (Dagbladet 2020 6/6 ligger på Solli, der testen ble gjort). Organization/WebSite med @id, BreadcrumbList på undersider, FAQPage speilet fra de synlige spørsmålene. Ingen aggregateRating (presseterninger gir ikke stjerner i Google uansett).
- **Synlig NAP** i footeren på alle sider og i praktisk-seksjonen på hver restaurantside; åpningstider på norsk («til 23.00», ikke «to»).
- **Endrede åpningstider** (jul, påske, helligdager) legges inn på restauranten i Sanity under Åpningstider → «Endrede åpningstider». De vises under tabellen på restaurantsidene, landingssidene og /kontakt/ fra 60 dager før (`kv.SPECIAL_WINDOW_DAYS`), forsvinner dagen etter at de er passert (Oslo-tid), og står i JSON-LD og llms.txt. Ligger alle mellom 15.12 og 6.1, heter blokken «Jul og nyttår». Google-profilen og Facebook må endres for seg. Har du lagt dem inn i `content/venues.json` (hours.special) i stedet, må de opp i Sanity før push, ellers skriver bygget dem bort: `TORR=1 npx sanity exec scripts/endrede-tider.ts --with-user-token` fra `studio-kverneriet/`, deretter uten `TORR=1`. Skriptet rører ikke tider som allerede ligger i Sanity (`OVERSKRIV=1` for å bytte).
- **FAQ** på alle sider med sanne svar fra datalaget (hvor, åpningstider, booking, take-away, barnemeny, glutenfrie fries, priser, veibeskrivelse).
- **`llms.txt`** med restaurantfakta, adresser, meny-lenker, booking-lenker og pakker; `robots.txt` slipper GPTBot, ClaudeBot, PerplexityBot og Google-Extended inn.
- **Titler/beskrivelser** innenfor visningsgrensene med «burger» + sted på alle 13 sider; H1 med restaurantnavn; landingssider med sted og produkt i overskrifter, norsk late night-vokabular og lenker til restaurantene.
- **Ytelse:** responsive bilder (`<picture>` med WebP, srcset 480–2000 px, width/height mot layout-hopp, `fetchpriority="high"` på hero), én CSS-fil i stedet for ti i kjede, Google Fonts lastet riktig (den gamle `@import`-en lå etter `@font-face` og ble ignorert), Bourton forhåndslastet, Dagbladet-terningen 55 KB.
- **Ikoner:** `favicon.ico`, SVG-ikon, apple-touch-icon og `site.webmanifest` (generert fra logomerket, `assets/icons/`).
- **Sporing:** alle CTA-er og utgående bestillingslenker har `data-track="handling:sted:kanal"` → `window.dataLayer` (`kv_click`). OrderX-lenkene har UTM. Lim inn GTM-containeren i `<head>` (via `tools/seo_head.py`) når kontoen er klar.

### Fortsatt åpent
- **Engelsk versjon** finnes bare klientside (localStorage) og indekseres ikke. Enten aksepter norsk-only, eller generer `/en/`-sider fra ordbøkene med hreflang.
- **Gruppeforespørsel** går via `mailto:` til backend finnes. Zenchef-avtalen dekker online booking.
- **Google Business Profile**-lenker (delingslenker per restaurant) og Instagram-profil bør inn i `venues.json` (`sameAs`) når de foreligger.
- Fasiliteter (høystoler, rullestol, parkering, hund) er bevisst ikke påstått – legg inn i FAQ når Kverneriet bekrefter.
- Validér på search.google.com/test/rich-results og meld inn `sitemap.xml` i Search Console ved lansering.

## Struktur

- `styles.css` + `tokens/` – designsystemets kilde (ett bevisst avvik: brødtekst Montserrat i stedet for Newsreader). `site.css` – sidelaget. Bygget slår dem sammen til `kverneriet.css`.
- `site.js` – språk, sporing, modal, booking (Zenchef-ramme + mailto), mobilmeny, scrollspy. `meny.js` – reserve-rendrer for menysidene.
- `assets/img/` – originalfoto fra Dropbox-arkivet; `assets/img/r/` – genererte varianter (kan slettes og bygges på nytt). Piknikserien har et barn på bildene: `ta-hero.jpg`, `craft-pack.jpg` og `ta-press-boxes.jpg` er fysisk beskåret uten barnet – ikke bytt tilbake til originalene.
- `assets/press/` – avislogoer (SVG-masker, PNG for Tønsbergs Blad og Mer av Oslo), Dagbladets terning (ekte, 256 px).
- `tools/press-confirmed-2026-09-15.json` – de 90 verifiserte omtalene (rådata for `media.py`).
- `tools/bundle*.py` – pakker sider til selvstendig HTML for Figma-import (html.to.design).

## Designsystem-regler

Bourton kun til display/uppercase, korall kun på handlinger, maks én mørk (teal) seksjon per side, Barlow Condensed til etiketter.
