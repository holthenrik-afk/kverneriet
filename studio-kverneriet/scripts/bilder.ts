// Lager «Bilder på nettsiden» i Sanity: ett dokument per bilde som står i koden, med bildet som står der i dag
// (Viktor 26.11.2026). Listen kommer fra `python3 tools/site_images.py plasser`.
//
// Kjør fra studio-kverneriet/ etter `npx sanity deploy`:  npx sanity exec scripts/bilder.ts --with-user-token
// Prøvekjøring uten å skrive:                          TORR=1 npx sanity exec scripts/bilder.ts --with-user-token
//
// Nye bilder får et dokument med bildet fra koden. Dokumenter som finnes, får bare ny plassering og tekst.
// Bildet og alt-teksten Viktor har valgt, røres aldri. Lokale bilder lastes opp fra ../assets/img. Bilder som
// allerede ligger i Sanity (toppbildene på noen landingssider), brukes som de er.
import {execFileSync} from 'node:child_process'
import {createReadStream} from 'node:fs'
import {basename, resolve} from 'node:path'
import {getCliClient} from 'sanity/cli'

const client = getCliClient({apiVersion: '2025-02-19', perspective: 'raw'})
const TORR = Boolean(process.env.TORR)
const ROT = resolve(process.cwd(), '..')

type Plass = {_id: string; key: string; omrade: string; side: string; hvor: string; rekkefolge: number; standard: string; alt: string}

const plasser: Plass[] = JSON.parse(execFileSync('python3', [resolve(ROT, 'tools/site_images.py'), 'plasser'], {cwd: ROT, encoding: 'utf-8'}))
const finnes = new Map<string, Record<string, unknown>>(
  (await client.fetch<Record<string, unknown>[]>('*[_type == "siteImage"]{_id, hvor, side, omrade, rekkefolge, key}')).map((d) => [String(d._id), d]),
)

const opplastet = new Map<string, string>()
const bildeRef = async (standard: string): Promise<string> => {
  if (opplastet.has(standard)) return opplastet.get(standard)!
  let ref: string
  const cdn = standard.match(/^https:\/\/cdn\.sanity\.io\/images\/[^/]+\/[^/]+\/([0-9a-f]+-\d+x\d+)\.([a-z]+)$/)
  if (cdn) {
    ref = `image-${cdn[1]}-${cdn[2]}`
    if (!(await client.getDocument(ref))) throw new Error(`Fant ikke ${ref} i Sanity (${standard})`)
  } else if (standard.startsWith('/assets/img/')) {
    const fil = resolve(ROT, standard.replace(/^\//, ''))
    ref = TORR ? `image-torr-${basename(fil)}` : (await client.assets.upload('image', createReadStream(fil), {filename: basename(fil)}))._id
  } else {
    throw new Error(`Ukjent bilde: ${standard}`)
  }
  opplastet.set(standard, ref)
  return ref
}

let nye = 0
let endret = 0
const tx = client.transaction()
for (const p of plasser) {
  const tekst = {key: p.key, omrade: p.omrade, side: p.side, hvor: p.hvor, rekkefolge: p.rekkefolge}
  for (const id of [p._id, `drafts.${p._id}`]) {
    const d = finnes.get(id)
    if (!d) continue
    const ulik = Object.entries(tekst).filter(([k, v]) => d[k] !== v)
    if (ulik.length) {
      tx.patch(id, (x) => x.set(tekst))
      endret++
      console.log(`  oppdaterer ${id}: ${ulik.map(([k]) => k).join(', ')}`)
    }
  }
  if (finnes.has(p._id) || finnes.has(`drafts.${p._id}`)) continue
  const ref = await bildeRef(p.standard)
  tx.createIfNotExists({
    _id: p._id,
    _type: 'siteImage',
    ...tekst,
    photo: {_type: 'photo', asset: {_type: 'reference', _ref: ref}, alt: p.alt},
    standardRef: ref,
    standardAlt: p.alt,
  })
  nye++
  console.log(`  nytt: ${p._id} ← ${p.standard}`)
}

if (!TORR && (nye || endret)) await tx.commit({visibility: 'async'})
console.log(`${TORR ? 'Prøvekjøring: ' : ''}${nye} nye bilder, ${endret} oppdatert, ${plasser.length} i alt`)
