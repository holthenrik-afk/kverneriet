// Viktor 02.12.2026: fant ikke brødteksten på Om oss eller hvor /packages/ redigeres, og sendte en ny historie med bilder.
//
// Kjør fra studio-kverneriet/:  OM=<sti til om-import.json> npx sanity exec scripts/om-oss-02-12.ts --with-user-token
// Prøvekjøring:                 TORR=1 OM=… npx sanity exec scripts/om-oss-02-12.ts --with-user-token
//
// 1. Lager «Selskapsmenyer (/packages/)» med menyene, barnemenyprisen og regelen fra Innstillinger (feltene der er skjult nå).
// 2. Lager «Om oss (/om/)» med tittel, ingress og kapitlene. Bildene lastes opp fra disken. Finnes dokumentet fra før, røres det ikke.
// 3. Tømmer overstyringen av om.title under Tekster på nettsiden, for tittelen står nå i «Om oss (/om/)».
import {createReadStream, readFileSync} from 'node:fs'
import {basename} from 'node:path'
import {getCliClient} from 'sanity/cli'

const c = getCliClient({apiVersion: '2025-08-15'})
const TORR = Boolean(process.env.TORR)
const OM = process.env.OM
if (!OM) throw new Error('Sett OM til stien til om-import.json')

type Kapittel = {key: string; title?: {no: string; en?: string}; text: {no: string; en?: string}; bilde?: string; alt?: string; hotspot?: {x: number; y: number; width: number; height: number}}
const imp: {title: {no: string; en?: string}; lede?: {no: string; en?: string}; chapters: Kapittel[]; seoDescription?: string} = JSON.parse(readFileSync(OM, 'utf-8'))

// 1. Selskapsmenyene
const inn = await c.getDocument('siteSettings')
if (!(await c.getDocument('packagesPage'))) {
  const dok = {_id: 'packagesPage', _type: 'packagesPage', packages: inn?.packages || [], kidsPrice: inn?.kidsPrice, packagesNote: inn?.packagesNote}
  console.log(`packagesPage: ${(dok.packages as unknown[]).length} menyer, barnemeny fra ${dok.kidsPrice} kr`)
  if (!TORR) await c.createIfNotExists(dok)
} else console.log('packagesPage finnes fra før, rører det ikke')

// 2. Om oss
if (await c.getDocument('aboutPage')) {
  console.log('aboutPage finnes fra før, rører det ikke')
} else {
  const kapitler = []
  for (const k of imp.chapters) {
    let photo
    if (k.bilde) {
      const asset = TORR ? {_id: 'image-torr'} : await c.assets.upload('image', createReadStream(k.bilde), {filename: basename(k.bilde)})
      photo = {_type: 'photo', asset: {_type: 'reference', _ref: asset._id}, alt: k.alt || '', ...(k.hotspot ? {hotspot: {_type: 'sanity.imageHotspot', ...k.hotspot}} : {})}
      console.log(`  ${k.key}: lastet opp ${basename(k.bilde)} -> ${asset._id}`)
    }
    kapitler.push({
      _key: k.key,
      _type: 'aboutChapter',
      ...(k.title?.no ? {title: {_type: 'localizedString', ...k.title}} : {}),
      text: {_type: 'localizedText', ...k.text},
      ...(photo ? {photo} : {}),
    })
  }
  const dok = {
    _id: 'aboutPage',
    _type: 'aboutPage',
    title: {_type: 'localizedString', ...imp.title},
    ...(imp.lede?.no ? {lede: {_type: 'localizedText', ...imp.lede}} : {}),
    chapters: kapitler,
    ...(imp.seoDescription ? {seoDescription: imp.seoDescription} : {}),
  }
  console.log(`aboutPage: «${imp.title.no}», ${kapitler.length} kapitler, ${kapitler.filter((k) => 'photo' in k).length} bilder`)
  if (!TORR) await c.createIfNotExists(dok)
}

// 3. om.title under Tekster på nettsiden
// Kjør med TITTEL=1 etter at koden som leser «Om oss (/om/)» er publisert, ellers bygger webhooken den gamle siden uten tittelen.
const t = process.env.TITTEL ? await c.getDocument('tekst-om-title') : null
if (t && (t.no || t.en)) {
  console.log(`tekst-om-title: tømmer «${t.no}» (står nå i Om oss)`)
  if (!TORR) await c.patch('tekst-om-title').unset(['no', 'en']).commit()
}
console.log(TORR ? 'Prøvekjøring, ingenting skrevet.' : 'Ferdig.')
