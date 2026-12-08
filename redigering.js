/* «Rediger på siden» i Sanity Studio (Presentation-verktøyet, 08.12.2026).

   Lastes av site.js bare når siden vises inne i Studio (kverneriet.sanity.studio, eller localhost:3333 lokalt), så de
   som besøker kverneriet.no merker ingenting. Det gjør tre ting:
   1. Kobler hver tekst med data-i18n til sitt siteText-dokument, og hvert bilde med data-bilde til sitt
      siteImage-dokument. content/redigering-kart.json (fra tools/fetch_sanity.py) sier hvilke som finnes, så et
      klikk aldri åpner et dokument som ikke finnes. Elementer som allerede har data-sanity fra bygget
      (landingssidene, restaurantene, karusellkortene, åpningstidene og presseomtalene, se kv.kilde()), beholder det.
      Toppmenyen, mobilmenyen og bunnlinjen kobles ikke, så de kan brukes til å gå mellom sider. Tekstene der
      ligger under «Tekster på nettsiden → Meny og bunnlinje».
   2. Starter overleggene fra @sanity/visual-editing-standalone: blå ramme når musa er over, og et klikk åpner
      feltet i Studio. Alt eller Cmd+\ skrur rammene av, så lenker og knapper kan brukes.
   3. Holder Studio og siden i takt når man går til en annen side. Nettsiden er vanlige sider, ikke en app,
      så siden lastes på nytt i stedet for å bytte innhold.

   Pakken ligger på siden selv (assets/vendor/), ikke på et CDN, fordi koden som kjører her får redaktørens
   tilgang i Studio. Studio viser den publiserte siden: en endring synes etter Publish og et nytt bygg
   (omtrent ett minutt), og oppdater-knappen i Studio laster siden på nytt. */

const VERSJON = '2.0.4' // låst; oppdatering er beskrevet i assets/vendor/visual-editing-standalone-*/README.txt
const PAKKE = `/assets/vendor/visual-editing-standalone-${VERSJON}`
const STUDIO = 'https://kverneriet.sanity.studio'

// Tekstene som ikke har data-i18n, fordi de står likt på norsk og engelsk (FASTE i tools/site_texts.py).
const FASTE = [
  ['home.h1', '.hero-home h1', '/'],
  ['ta.badge', 'main span.badge', '/takeaway/'],
  ['ta.h1', 'main h1.hero-title', '/takeaway/'],
]
// Tekster med data-i18n som styres av et annet dokument enn siteText (felt med no og en)
const ANDRE = {
  'home.heroSub': ['siteSettings', 'siteSettings', 'heroSub'],
  'home.lede': ['siteSettings', 'siteSettings', 'heroLede'],
}
// Navigasjonen skal kunne brukes inne i Studio
const IKKE_KOBLE = '.site-header, #mobile-panel, .site-footer, .skip-link'

// Rammene følger musa, og musa treffer det øverste laget. Toppbildene ligger under en mørk toning, en video
// og tekstfeltet, så uten dette kan de ikke klikkes. Lagene slipper musa gjennom til bildet, mens tekstene
// og knappene i dem fortsatt kan klikkes.
const GJENNOM = `
  .hero-dark__scrim,.cta-band__scrim,.hero-dark video,.hero-home video,.cta-band video,.photo--scrim::after{pointer-events:none}
  .hero-dark__content,.cta-band__inner,.hero-home__inner{pointer-events:none}
  .hero-dark__content *,.cta-band__inner *,.hero-home__inner *{pointer-events:auto}`

const tekstId = (k) => 'tekst-' + k.replace(/[^A-Za-z0-9_-]/g, '-')
const fastId = (k) => 'tekst-' + k.replace('.', '-')
const bildeId = (k) => 'bilde-' + k.replace(/\./g, '-')

async function start() {
  const stil = document.createElement('link')
  stil.rel = 'stylesheet'
  stil.href = `${PAKKE}/styles.css`
  document.head.append(stil)
  const gjennom = document.createElement('style')
  gjennom.textContent = GJENNOM
  document.head.append(gjennom)

  const [ve, kart] = await Promise.all([
    import(`${PAKKE}/index.js`),
    fetch('/content/redigering-kart.json', {cache: 'no-cache'})
      .then((r) => (r.ok ? r.json() : {}))
      .catch(() => ({})),
  ])
  const {enableVisualEditing, createDataAttribute} = ve
  const tekster = new Set(kart.tekster || [])
  const bilder = new Set(kart.bilder || [])
  const attr = (id, type, path) => createDataAttribute({id, type, path, baseUrl: STUDIO}).toString()

  // Elementer vi har merket selv, så de kan merkes på nytt når språket byttes
  const MERKE = 'data-kv-rediger'
  function merk() {
    const felt = document.documentElement.lang === 'en' ? 'en' : 'no'
    for (const el of document.querySelectorAll(`[${MERKE}]`)) {
      el.removeAttribute('data-sanity')
      el.removeAttribute(MERKE)
    }
    const sett = (el, verdi) => {
      if (el.hasAttribute('data-sanity') || el.closest(IKKE_KOBLE)) return // fra bygget går foran
      el.setAttribute('data-sanity', verdi)
      el.setAttribute(MERKE, '')
    }
    for (const el of document.querySelectorAll('[data-i18n],[data-i18n-html]')) {
      const k = el.getAttribute('data-i18n') || el.getAttribute('data-i18n-html')
      if (ANDRE[k]) {
        const [id, type, sti] = ANDRE[k]
        sett(el, attr(id, type, `${sti}.${felt}`))
      } else if (tekster.has(k)) sett(el, attr(tekstId(k), 'siteText', felt))
    }
    for (const el of document.querySelectorAll('[data-bilde]')) {
      const k = el.getAttribute('data-bilde')
      if (bilder.has(k)) sett(el, attr(bildeId(k), 'siteImage', 'photo'))
    }
    const side = location.pathname.replace(/index\.html$/, '')
    for (const [k, velger, paa] of FASTE) {
      if (side !== paa || !tekster.has(k)) continue
      const el = document.querySelector(velger)
      if (el) sett(el, attr(fastId(k), 'siteText', 'no'))
    }
  }
  merk()
  // site.js bytter språk ved å sette lang på <html>. Da skal klikkene gå til det engelske feltet.
  new MutationObserver(merk).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']})

  enableVisualEditing({
    zIndex: 2147483000,
    history: {
      subscribe(navigate) {
        // Fortell Studio hvilken side som vises, så riktig dokument åpnes ved siden av
        navigate({type: 'push', url: location.href})
        const tilbake = () => navigate({type: 'pop', url: location.href})
        addEventListener('popstate', tilbake)
        return () => removeEventListener('popstate', tilbake)
      },
      update(u) {
        // Bare sider på samme nettsted, aldri javascript: eller andre adresser
        let ny
        try {
          ny = new URL(u.url, location.href)
        } catch {
          return
        }
        if (ny.origin !== location.origin || ny.href === location.href) return
        if (u.type === 'push') location.assign(ny.href)
        else if (u.type === 'replace') location.replace(ny.href)
      },
    },
    refresh(p) {
      // Oppdater-knappen i Studio: last siden på nytt. Endringer mens man skriver synes ikke før Publish og et nytt
      // bygg, så da lar vi siden stå i stedet for å laste den på nytt for hvert tastetrykk.
      if (p.source === 'manual') {
        location.reload()
        return new Promise(() => {})
      }
      return Promise.resolve()
    },
  })
}

start().catch((feil) => console.warn('Rediger på siden: fikk ikke startet', feil))
