// Viktors punkter fra møtet 27.11.2026. Engangsskript, kjøres etter at koden er pushet og Studio deployet.
//
// Kjør fra studio-kverneriet/:  npx sanity exec scripts/viktor-27-11.ts --with-user-token
// Prøvekjøring uten å skrive:   TORR=1 npx sanity exec scripts/viktor-27-11.ts --with-user-token
// Forsidekortet (punkt 6):      KORT=1 npx sanity exec scripts/viktor-27-11.ts --with-user-token
//   Kjøres først når koden med siden private-rom er publisert. Med gammel kode lenker kortet til forsiden.
//
// 0. Helt tomme rader i åpningstidene fjernes. Studio krever nå dager og klokkeslett, så en tom rad sperrer Publish.
// 1. «Drikkemeny og barnemeny (PDF)» (menuPdfs) lages med PDF-ene som ligger på restaurantene i dag.
// 2. «Private rom (Chambre Séparée)» (privateRooms) lages skjult, med ingressen fra forsidekortet, ett rom per
//    restaurant og bildet fra Tønsberg. Viktor skriver teksten og legger inn bildene, og slår på siden selv.
// 3. Landingssidene Fries og Soft serve lages med teksten som står på nettsiden i dag (content/landing.json).
// 4. «Barnemeny 169 kr» blir «Barnemeny fra 99 kr» på Julebord og Selskap, og barneburgeren koster 179 kr.
// 5. Viktors to tekster om barnemenyen tas bort. Ordlyden hans er nå standardteksten i koden, med prisen fra
//    Innstillinger («fra 99 kr»). Linjen «Mer info om våre ulike selskapsmenyer» er en lenke til /packages/.
// 6. Forsidekortet «Chambre Séparée» lenker til private rom. Så lenge siden er skjult, går det til /selskap/.
//
// Alt lages med createIfNotExists, og tekster endres bare hvis de står som de gjorde 27.11. Er noe endret
// siden, hoppes det over med en melding, så skriptet aldri skriver over det Viktor har gjort.
import {execFileSync} from 'node:child_process'
import {resolve} from 'node:path'
import {getCliClient} from 'sanity/cli'

const client = getCliClient({apiVersion: '2025-02-19'})
const TORR = Boolean(process.env.TORR)
const ROT = resolve(process.cwd(), '..')
const tx = client.transaction()
let antall = 0
const logg = (s: string) => console.log(`  ${s}`)

type Blokk = {_type: 'block'; _key: string; style: string; markDefs: unknown[]; children: {_type: 'span'; _key: string; text: string; marks: string[]}[]}
type Fakta = {_key: string; label: string; text: string; href?: string}

// 0. Tomme rader i åpningstidene
const tomme: {_id: string; k?: string[]; b?: string[]}[] = await client.fetch(
  '*[_type == "venue" && !(_id in path("drafts.**"))]{_id, "k": kitchen[!defined(days) && !defined(opens) && !defined(closes)]._key, "b": bar[!defined(days) && !defined(closes)]._key}',
)
for (const t of tomme) {
  const stier = [...(t.k || []).map((k) => `kitchen[_key=="${k}"]`), ...(t.b || []).map((k) => `bar[_key=="${k}"]`)]
  if (!stier.length) continue
  tx.patch(t._id, (p) => p.unset(stier))
  antall++
  logg(`${t._id}: fjerner ${stier.length} tom(me) rad(er) i åpningstidene (${stier.join(', ')})`)
}

// 1. PDF-ene
const venues: {_id: string; slug: string; drinks?: string; kids?: string}[] = await client.fetch(
  '*[_type == "venue" && !(_id in path("drafts.**"))]{_id, slug, "drinks": drinksPdf.asset._ref, "kids": kidsPdf.asset._ref}',
)
const fil = (ref?: string) => (ref ? {_type: 'file', asset: {_type: 'reference', _ref: ref}} : undefined)
const v = Object.fromEntries(venues.map((x) => [x.slug, x]))
const barn = v.majorstua?.kids || v.tonsberg?.kids || v.solli?.kids
if (new Set(venues.map((x) => x.kids).filter(Boolean)).size > 1) logg('OBS: barnemenyen er ikke lik på alle tre. Bruker Majorstua sin.')
tx.createIfNotExists({
  _id: 'menuPdfs',
  _type: 'menuPdfs',
  ...Object.fromEntries(
    Object.entries({kidsPdf: fil(barn), drinksMajorstua: fil(v.majorstua?.drinks), drinksSolli: fil(v.solli?.drinks), drinksTonsberg: fil(v.tonsberg?.drinks)}).filter(([, x]) => x),
  ),
})
antall++
logg(`menuPdfs: barnemeny ${barn}, drikke ${venues.map((x) => `${x.slug}=${x.drinks}`).join(', ')}`)

// 2. Private rom, skjult
const kort: {sub?: {no: string; en?: string}; photo?: {asset?: {_ref: string}; alt?: string}} =
  (await client.fetch('*[_id == "frontCarousels"][0].occasionCards[_key == "privaterom"][0]{sub, photo}')) || {}
const rom = (restaurant: string, navn: string, bilde?: {asset?: {_ref: string}; alt?: string}) => ({
  _key: restaurant,
  _type: 'privateRoom',
  restaurant,
  title: {_type: 'localizedString', no: navn, en: navn},
  ...(bilde?.asset ? {photo: {_type: 'photo', asset: {_type: 'reference', _ref: bilde.asset._ref}, alt: bilde.alt || navn}} : {}),
})
tx.createIfNotExists({
  _id: 'privateRooms',
  _type: 'privateRooms',
  vis: false,
  eyebrow: {_type: 'localizedString', no: 'Private rom', en: 'Private rooms'},
  title: {_type: 'localizedString', no: 'Chambre Séparée', en: 'Chambre Séparée'},
  ...(kort.sub?.no ? {intro: {_type: 'localizedText', no: kort.sub.no, ...(kort.sub.en ? {en: kort.sub.en} : {})}} : {}),
  rooms: [
    rom('majorstua', 'Chambre Séparée Majorstua'),
    rom('solli', 'Chambre Séparée Solli'),
    rom('tonsberg', 'Chambre Séparée Tønsberg', kort.photo ? {...kort.photo, alt: 'Chambre Séparée i Tønsberg'} : undefined),
  ],
})
antall++
logg(`privateRooms: skjult, tre rom, bilde i Tønsberg: ${kort.photo?.asset?._ref || 'mangler'}`)

// 3. Fries og Soft serve, med teksten fra content/landing.json og SEO fra tools/pages.py
const py = `import sys, json; sys.path.insert(0, 'tools'); import kv, pages
print(json.dumps([dict(l, seo=pages.PAGES[l['slug']]) for l in kv.landing() if l['slug'] in ('fries', 'soft-serve')], ensure_ascii=False))`
const landing: Record<string, unknown>[] = JSON.parse(execFileSync('python3', ['-c', py], {cwd: ROT, encoding: 'utf-8'}))
const finnes = new Set<string>(await client.fetch('*[_type == "landingPage"]._id'))
for (const l of landing) {
  const id = `landing-${l.slug}`
  if (finnes.has(id)) {
    logg(`${id} finnes, røres ikke`)
    continue
  }
  const body = l.body as unknown
  if (!Array.isArray(body) || body.some((p) => typeof p !== 'string' || /[<>&*[\]]/.test(p))) throw new Error(`${id}: brødteksten er ikke rene avsnitt`)
  const blokker: Blokk[] = (body as string[]).map((t, i) => ({
    _type: 'block', _key: `b${i}`, style: 'normal', markDefs: [], children: [{_type: 'span', _key: `s${i}`, text: t, marks: []}],
  }))
  const fakta: Fakta[] = ((l.facts as string[][]) || []).map((f, i) => ({_key: `f${i}`, _type: 'fact', label: f[0], text: f[1], ...(f[2] ? {href: f[2]} : {})}))
  const seo = l.seo as {title: string; desc: string}
  tx.createIfNotExists({
    _id: id,
    _type: 'landingPage',
    slug: l.slug,
    seoTitle: seo.title,
    seoDescription: seo.desc,
    eyebrow: l.eyebrow,
    h1: l.h1,
    sub: l.sub,
    sectionEyebrow: l.sec_eyebrow,
    h2: l.h2,
    body: blokker,
    factsTitle: l.facts_title,
    facts: fakta,
    factsNote: l.facts_note,
  })
  antall++
  logg(`${id}: lages med ${blokker.length} avsnitt og ${fakta.length} faktapunkter`)
}

// 4. Barnemenyen på Julebord og Selskap, og barneburgeren 179 kr
const sider: {_id: string; facts?: Fakta[]; body?: Blokk[]}[] = await client.fetch('*[_id in ["landing-julebord", "landing-selskap"]]{_id, facts, body}')
for (const s of sider) {
  for (const f of s.facts || []) {
    if (f.text?.includes('Barnemeny 169 kr')) {
      const ny = f.text.replace('Barnemeny 169 kr', 'Barnemeny fra 99 kr')
      tx.patch(s._id, (p) => p.set({[`facts[_key=="${f._key}"].text`]: ny}))
      antall++
      logg(`${s._id} fakta «${f.label}»: «${f.text}» → «${ny}»`)
    }
  }
  for (const b of s.body || []) {
    for (const c of b.children || []) {
      if (c.text?.includes('barnemeny til 169 kr')) {
        const ny = c.text.replace('barnemeny til 169 kr', 'barnemeny fra 99 kr')
        tx.patch(s._id, (p) => p.set({[`body[_key=="${b._key}"].children[_key=="${c._key}"].text`]: ny}))
        antall++
        logg(`${s._id} brødtekst: «…barnemeny til 169 kr…» → «…barnemeny fra 99 kr…»`)
      }
    }
  }
}
const menyer: {_id: string; seksjon?: string; items?: {_key: string; name: string; price: string}[]}[] = await client.fetch(
  '*[_type == "menu" && !(_id in path("drafts.**"))]{_id, "seksjon": sections[id.current == "kids"][0]._key, "items": sections[id.current == "kids"][0].items[]{_key, name, price}}',
)
for (const m of menyer) {
  const burger = (m.items || []).find((i) => i.name === 'Hamburger & Fries' && i.price === '169.-')
  if (!m.seksjon || !burger) continue
  tx.patch(m._id, (p) => p.set({[`sections[_key=="${m.seksjon}"].items[_key=="${burger._key}"].price`]: '179.-'}))
  antall++
  logg(`${m._id}: Hamburger & Fries 169.- → 179.-`)
}

// 5. Viktors tekster om barnemenyen
const tekster: Record<string, {no: string; en: string}> = {
  'tekst-f-packageHint': {no: 'Bordet velger én meny. Barnemeny for gjester under 12.\nMer info om våre ulike selskapsmenyer.', en: 'The table chooses one package. Kids menu for guests under 12.'},
  'tekst-pk-kids': {no: 'Barnemeny for gjester under 12 år.', en: 'Kids menu for guests under 12.'},
}
const naa: {_id: string; _rev: string; no?: string; en?: string}[] = await client.fetch('*[_id in $ider]{_id, _rev, no, en}', {ider: Object.keys(tekster)})
for (const t of naa) {
  const m = tekster[t._id]
  if (t.no !== m.no || t.en !== m.en) {
    logg(`${t._id} er endret siden 27.11 («${t.no}» / «${t.en}»), røres ikke`)
    continue
  }
  tx.patch(t._id, (p) => p.ifRevisionId(t._rev).unset(['no', 'en']))
  antall++
  logg(`${t._id}: Viktors tekst tas bort, standardteksten med «fra 99 kr» brukes`)
}

// 6. Forsidekortet
const kortet: {lenke?: string; side?: string} = (await client.fetch('*[_id == "frontCarousels"][0].occasionCards[_key == "privaterom"][0]{lenke, side}')) || {}
if (!process.env.KORT) logg('frontCarousels: venter (kjør med KORT=1 når koden er publisert)')
else if (kortet.lenke === 'side' && kortet.side === 'selskap') {
  tx.patch('frontCarousels', (p) => p.set({'occasionCards[_key=="privaterom"].side': 'private-rom'}))
  antall++
  logg('frontCarousels: kortet «Chambre Séparée» lenker til private rom (til /selskap/ så lenge siden er skjult)')
} else logg(`frontCarousels: kortet lenker til ${kortet.lenke}/${kortet.side}, røres ikke`)

// Utkast av dokumentene over blir ikke endret. Publiserer Viktor et utkast senere, vinner det.
const utkast: string[] = await getCliClient({apiVersion: '2025-02-19', perspective: 'raw'}).fetch(
  '*[_id in path("drafts.**") && _id in $ider]._id',
  {ider: ['drafts.landing-julebord', 'drafts.landing-selskap', 'drafts.menu-majorstua', 'drafts.menu-tonsberg', 'drafts.frontCarousels', 'drafts.menuPdfs', 'drafts.privateRooms',
    'drafts.landing-fries', 'drafts.landing-soft-serve', ...tomme.map((t) => `drafts.${t._id}`), ...Object.keys(tekster).map((t) => `drafts.${t}`)]},
)
if (utkast.length) logg(`OBS, utkast finnes og røres ikke: ${utkast.join(', ')}`)

if (!TORR) await tx.commit()
console.log(`${TORR ? 'Prøvekjøring: ' : ''}${antall} endringer`)
