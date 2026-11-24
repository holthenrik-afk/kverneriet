// Legger kortene i karusellene på forsiden inn i Sanity («Karusellene på forsiden», dokumentet frontCarousels),
// kobler PDF-ene som allerede ligger i Sanity til restaurantene, så Viktor ser dem i Studio, og fyller inn
// innholdet til /packages/ (innledning, alle får, bordet deler) på matpakkene som mangler det (Viktor 23.11.2026).
// Kjør det rett etter `npx sanity deploy`, før noen rekker å skrive i de nye feltene.
//
// Kjør fra studio-kverneriet/ etter `npx sanity deploy`:  npx sanity exec scripts/karuseller.ts --with-user-token
// Prøvekjøring uten å skrive:                          TORR=1 npx sanity exec scripts/karuseller.ts --with-user-token
//
// Kortene leses fra ../content/site-copy.json (storyCards og occasionCards), som er det nettsiden viser i dag.
// Bildene lastes opp fra ../assets/img. Finnes dokumentet fra før, stopper scriptet, så det aldri skriver over
// endringer gjort i Studio. ERSTATT=1 skriver over likevel.
import {createReadStream, readFileSync} from 'node:fs'
import {basename, resolve} from 'node:path'
import {getCliClient} from 'sanity/cli'

// raw: ellers ser scriptet bare publiserte dokumenter, og sjekkene for utkast virker ikke.
const client = getCliClient({apiVersion: '2025-02-19', perspective: 'raw'})
const TORR = Boolean(process.env.TORR)
const ERSTATT = Boolean(process.env.ERSTATT)
const ROT = resolve(process.cwd(), '..')

type Tekst = {no: string; en?: string}
type Kort = {key: string; image: string; alt?: Tekst; stikkord?: Tekst; title: Tekst; sub?: Tekst; lenketekst?: Tekst; href: string}

const sc = JSON.parse(readFileSync(resolve(ROT, 'content/site-copy.json'), 'utf-8')) as {storyCards: Kort[]; occasionCards: Kort[]}

const lenke = (href: string): {lenke: string; side?: string; url?: string} => {
  const fast: Record<string, string> = {'#book': 'book', '#order': 'order', '#drinks': 'drinks', '#kids': 'kids', giftcard: 'giftcard'}
  if (fast[href]) return {lenke: fast[href]}
  if (/^https?:\/\//.test(href)) return {lenke: 'url', url: href}
  return {lenke: 'side', side: href}
}

const lokalt = (t?: Tekst) => (t?.no ? {_type: 'localizedString', no: t.no, ...(t.en ? {en: t.en} : {})} : undefined)
const lokaltTekst = (t?: Tekst) => (t?.no ? {_type: 'localizedText', no: t.no, ...(t.en ? {en: t.en} : {})} : undefined)

const bilder = new Map<string, string>()
const lastOpp = async (sti: string): Promise<string> => {
  if (bilder.has(sti)) return bilder.get(sti)!
  if (TORR) {
    bilder.set(sti, `image-torr-${basename(sti)}`)
    return bilder.get(sti)!
  }
  const fil = resolve(ROT, sti.replace(/^\//, ''))
  const asset = await client.assets.upload('image', createReadStream(fil), {filename: basename(fil)})
  bilder.set(sti, asset._id)
  return asset._id
}

const tilSanity = async (k: Kort) => {
  if (!k.image.startsWith('/assets/')) throw new Error(`Kortet ${k.key} har bilde utenfor /assets/: ${k.image}`)
  const ref = await lastOpp(k.image)
  return Object.fromEntries(
    Object.entries({
      // _key er kortets nøkkel på nettsiden (story.<_key>.*, data-track). Den beholdes fra site-copy.json.
      _key: k.key,
      _type: 'carouselCard',
      photo: {_type: 'photo', asset: {_type: 'reference', _ref: ref}, alt: k.alt?.no || ''},
      stikkord: lokalt(k.stikkord),
      title: lokalt(k.title),
      sub: lokaltTekst(k.sub),
      lenketekst: lokalt(k.lenketekst),
      ...lenke(k.href),
    }).filter(([, v]) => v !== undefined),
  )
}

// Finnes dokumentet (publisert eller som utkast), røres ikke kortene. PDF-ene og pakkene fylles likevel ut,
// for de settes bare der feltene er tomme.
const finnes = await client.fetch('*[_id in ["frontCarousels", "drafts.frontCarousels"]][0]._id')
const kortene = !finnes || ERSTATT
if (!kortene) console.log('«Karusellene på forsiden» finnes allerede i Sanity. Kortene røres ikke (ERSTATT=1 skriver over).')

const storyCards = []
const occasionCards = []
if (kortene) {
  for (const k of sc.storyCards) storyCards.push(await tilSanity(k))
  for (const k of sc.occasionCards) occasionCards.push(await tilSanity(k))
}
const dok = {_id: 'frontCarousels', _type: 'frontCarousels', storyCards, occasionCards}

// PDF-ene ble lastet opp ved første import, men er ikke koblet til restaurantene. Kobles bare der feltet er tomt.
// Har en restaurant et upublisert utkast, kobles PDF-ene der også, ellers ville de forsvunnet når utkastet publiseres.
const venues: {_id: string; slug: string; drinksPdf?: unknown; kidsPdf?: unknown}[] = await client.fetch('*[_type == "venue"]{_id, slug, drinksPdf, kidsPdf}')
const venuesJson = JSON.parse(readFileSync(resolve(ROT, 'content/venues.json'), 'utf-8')) as {venues: {slug: string; menuPdf: {drinks?: string; kids?: string}}[]}
const fil = (url?: string) => {
  const m = url?.match(/cdn\.sanity\.io\/files\/[^/]+\/[^/]+\/([0-9a-f]+)\.pdf$/)
  return m ? {_type: 'file', asset: {_type: 'reference', _ref: `file-${m[1]}-pdf`}} : undefined
}

// create feiler hvis noen har opprettet dokumentet i Studio mens scriptet kjørte, i stedet for å skrive over det.
let tx = client.transaction()
if (kortene) tx = ERSTATT ? tx.createOrReplace(dok) : tx.create(dok)
const pdfer: string[] = []
for (const v of venues) {
  const pdf = venuesJson.venues.find((x) => x.slug === v.slug)?.menuPdf || {}
  const sett: Record<string, unknown> = {}
  if (!v.drinksPdf && fil(pdf.drinks)) sett.drinksPdf = fil(pdf.drinks)
  if (!v.kidsPdf && fil(pdf.kids)) sett.kidsPdf = fil(pdf.kids)
  if (Object.keys(sett).length) {
    tx = tx.patch(v._id, (p) => p.set(sett))
    pdfer.push(`${v.slug}: ${Object.keys(sett).join(', ')}`)
  }
}

// Matpakkene: innholdet til /packages/ fra venues.json, bare på pakker som ikke har noe av det fra før.
// fetch_sanity.py henter pakkene akkurat slik de står i Sanity, så uten dette ville /packages/ stått uten innhold.
type Pakke = {_key: string; name: string; intro?: string; everyone?: string[]; share?: string[]}
const FELT = ['intro', 'introEn', 'everyone', 'everyoneEn', 'share', 'shareEn'] as const
const innstillinger: {_id: string; packages?: Pakke[]}[] = await client.fetch('*[_id in ["siteSettings", "drafts.siteSettings"]]{_id, packages}')
const pakkerJson = (JSON.parse(readFileSync(resolve(ROT, 'content/venues.json'), 'utf-8')) as {org: {packages: {items: Record<string, unknown>[]}}}).org.packages.items
const pakker: string[] = []
for (const doc of innstillinger) {
  for (const p of doc.packages || []) {
    if (p.intro || p.everyone?.length || p.share?.length) continue
    const kilde = pakkerJson.find((x) => x.name === p.name)
    if (!kilde) continue
    const sett = Object.fromEntries(FELT.filter((f) => kilde[f] !== undefined).map((f) => [`packages[_key=="${p._key}"].${f}`, kilde[f]]))
    if (!Object.keys(sett).length) continue
    tx = tx.patch(doc._id, (q) => q.set(sett))
    pakker.push(`${doc._id}: ${p.name}`)
  }
}

if (TORR) {
  console.log(JSON.stringify(dok, null, 1).slice(0, 3000))
  console.log(`Prøvekjøring: ${storyCards.length} + ${occasionCards.length} kort, ${bilder.size} bilder, PDF-er: ${pdfer.join('; ') || 'ingen'}, pakker: ${pakker.join('; ') || 'ingen'}`)
} else {
  await tx.commit()
  console.log(`Lagt inn ${storyCards.length} + ${occasionCards.length} kort med ${bilder.size} bilder. PDF-er koblet: ${pdfer.join('; ') || 'ingen'}. Pakker fylt ut: ${pakker.join('; ') || 'ingen'}`)
}
