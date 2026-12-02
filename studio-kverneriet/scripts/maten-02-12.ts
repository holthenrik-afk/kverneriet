// Viktor 02.12.2026: fant ikke tekstene og bildene på /maten/. De lå i Innstillinger → Slik jobber vi (tekst og bilde),
// og titlene og stikkordene under Tekster på nettsiden → Forsiden. Nå står alt i dokumentet «Maten (/maten/)».
//
// Kjør fra studio-kverneriet/:  MAT=<sti til mat-import.json> npx sanity exec scripts/maten-02-12.ts --with-user-token
// Prøvekjøring:                 TORR=1 MAT=… npx sanity exec scripts/maten-02-12.ts --with-user-token
// Etter at koden er publisert:  TEKSTER=1 MAT=… (tømmer de gamle overstyringene, så de ryddes bort av sync-tekster.ts)
//
// mat-import.json lages av et lite Python-skript fra content/site-copy.json og content/site-texts.json: kortene fra
// craftItems med Viktors titler og stikkord fra Tekster på nettsiden og lenkene som sto i koden (CRAFT_LENKE).
import {readFileSync} from 'node:fs'
import {getCliClient} from 'sanity/cli'

const c = getCliClient({apiVersion: '2025-08-15'})
const TORR = Boolean(process.env.TORR)
if (!process.env.MAT) throw new Error('Sett MAT til stien til mat-import.json')
type L = {no: string; en?: string}
type Kort = {_key: string; kilde: number; title: L; stikkord?: L | null; text: L; lenke?: string; lenketekst?: L}
const imp: {eyebrow: L; title: L; lede: {no?: string; en?: string}; cards: Kort[]; tomOverstyringer: string[]} = JSON.parse(readFileSync(process.env.MAT, 'utf-8'))

if (await c.getDocument('matenPage')) {
  console.log('matenPage finnes fra før, rører det ikke')
} else {
  const inn = await c.getDocument('siteSettings')
  const gamle = (inn?.craftItems || []) as {photo?: Record<string, unknown>}[]
  const ls = (v: L) => ({_type: 'localizedString', no: v.no, ...(v.en ? {en: v.en} : {})})
  const lt = (v: L) => ({_type: 'localizedText', no: v.no, ...(v.en ? {en: v.en} : {})})
  const cards = imp.cards.map((k) => {
    const foto = gamle[k.kilde]?.photo
    if (!foto) throw new Error(`fant ikke bildet til ${k._key}`)
    return {
      _key: k._key,
      _type: 'matKort',
      ...(k.stikkord ? {stikkord: ls(k.stikkord)} : {}),
      title: ls(k.title),
      text: lt(k.text),
      photo: {...foto, _type: 'photo'},
      ...(k.lenke ? {lenke: k.lenke, lenketekst: ls(k.lenketekst as L)} : {}),
    }
  })
  const dok = {_id: 'matenPage', _type: 'matenPage', eyebrow: ls(imp.eyebrow), title: ls(imp.title), ...(imp.lede.no ? {lede: lt(imp.lede as L)} : {}), cards}
  console.log(`matenPage: ${cards.length} kort (${cards.map((k) => k._key).join(', ')})`)
  if (!TORR) await c.createIfNotExists(dok)
}

if (process.env.TEKSTER) {
  // Slås opp på nøkkelen, for _id-en er ikke alltid nøkkelen med bindestreker (ø og andre tegn byttes ut).
  const docs: {_id: string; key: string; no?: string; en?: string}[] = await c.fetch('*[_type == "siteText" && key in $k && !(_id in path("drafts.**"))]{_id, key, no, en}', {k: imp.tomOverstyringer})
  for (const d of docs.filter((d) => d.no || d.en)) {
    console.log(`${d.key}: tømmer «${d.no ?? d.en}»`)
    if (!TORR) await c.patch(d._id).unset(['no', 'en']).commit()
  }
}
console.log(TORR ? 'Prøvekjøring, ingenting skrevet.' : 'Ferdig.')
