import {defineConfig} from 'sanity'
import {structureTool, type StructureBuilder} from 'sanity/structure'
import {presentationTool, defineDocuments, defineLocations, type DocumentLocation} from 'sanity/presentation'
import {visionTool} from '@sanity/vision'
import {schemaTypes} from './schemaTypes'
import {LANDING_PAGES, SITE_IMAGE_AREAS, SITE_TEXT_AREAS} from './schemaTypes/documents'
import {PostPreview} from './preview/PostPreview'

// Kortene på forsiden står både øverst og inne i «Tekster på nettsiden», der Viktor leter etter tekstene.
// Det er samme dokument begge steder.
const karuseller = (S: StructureBuilder) =>
  S.listItem().title('Karusellene på forsiden').id('frontCarousels').child(S.document().schemaType('frontCarousels').documentId('frontCarousels').title('Karusellene på forsiden'))

const enkelt = (S: StructureBuilder, id: string, type: string, tittel: string) =>
  S.listItem().title(tittel).id(id).child(S.document().schemaType(type).documentId(id).title(tittel))

// Drikkemenyene og barnemenyen i PDF ligger under Menyer, der Viktor leter (27.11.2026).
const pdfer = (S: StructureBuilder) => enkelt(S, 'menuPdfs', 'menuPdfs', 'Drikkemeny og barnemeny (PDF)')
const privateRom = (S: StructureBuilder) => enkelt(S, 'privateRooms', 'privateRooms', 'Private rom (Chambre Séparée)')

// Om oss og /packages/ har egne dokumenter fra 02.12.2026, fordi Viktor ikke fant dem i Innstillinger. De står på toppnivå,
// under Landingssider og under «Tekster på nettsiden», og punktene heter det samme som sidene.
const omOss = (S: StructureBuilder) => enkelt(S, 'aboutPage', 'aboutPage', 'Om oss (/om/)')
// Maten fikk eget dokument samme dag, av samme grunn: tekst og bilder lå i Innstillinger → Slik jobber vi.
const maten = (S: StructureBuilder) => enkelt(S, 'matenPage', 'matenPage', 'Maten (/maten/)')
const tekstliste = (S: StructureBuilder, tittel: string, filter: string) =>
  S.documentTypeList('siteText').title(tittel).filter(filter).defaultOrdering([{field: 'rekkefolge', direction: 'asc'}]).initialValueTemplates([])
const selskapsmenyer = (S: StructureBuilder) =>
  S.listItem().title('Selskapsmenyer (/packages/)').id('selskapsmenyer').child(
    S.list()
      .title('Selskapsmenyer (/packages/)')
      .items([
        enkelt(S, 'packagesPage', 'packagesPage', 'Menyene, prisene og barnemenyen'),
        S.listItem().title('Overskrifter og tekster på siden').child(tekstliste(S, 'Tekster på /packages/', '_type == "siteText" && key match "pk.*"')),
      ]),
  )
// Alle tekstene på /maten/ står i dokumentet, så «Maten» under Tekster på nettsiden åpner det direkte.
const matenTekster = (S: StructureBuilder) => enkelt(S, 'matenPage', 'matenPage', 'Maten')
const omOgKontakt = (S: StructureBuilder) =>
  S.listItem().title('Om og kontakt').id('om-og-kontakt').child(
    S.list()
      .title('Om og kontakt')
      .items([
        omOss(S),
        S.divider(),
        S.listItem().title('Andre tekster på Om oss og Kontakt').child(tekstliste(S, 'Om og kontakt', '_type == "siteText" && omrade == "Om og kontakt"')),
      ]),
  )

const menyer = (S: StructureBuilder) =>
  S.listItem().title('Menyer').id('menyer').child(
    S.list()
      .title('Menyer')
      .items([
        pdfer(S),
        S.divider(),
        S.listItem().title('Matmenyene (skrives inn)').child(S.documentTypeList('menu').title('Matmenyene')),
      ]),
  )

// Landingssidene med sidenavn (Fries, Julebord …), i «Tekster på nettsiden» → Landingssider og på toppnivå.
// Det er de samme dokumentene begge steder (Viktor 27.11.2026: fant ikke teksten på Fries og Julebord).
const LANDINGSSIDER = LANDING_PAGES.map((p) => `/${p.value}/`)
const landingssider = (S: StructureBuilder) =>
  S.listItem().title('Landingssider').id('landingssider').child(
    S.list()
      .title('Landingssider')
      .items([
        ...LANDING_PAGES.map((p) => enkelt(S, `landing-${p.value}`, 'landingPage', p.title)),
        privateRom(S),
        selskapsmenyer(S),
        omOss(S),
        S.divider(),
        S.listItem().title('Lenker og knapper på landingssidene og /packages/').child(
          S.documentTypeList('siteText')
            .title('Lenker og knapper')
            .filter('_type == "siteText" && omrade == "Landingssider"')
            .defaultOrdering([{field: 'rekkefolge', direction: 'asc'}])
            .initialValueTemplates([]),
        ),
        S.listItem().title('Spørsmål og svar på landingssidene').child(
          S.documentTypeList('siteText')
            .title('Spørsmål og svar på landingssidene')
            .filter('_type == "siteText" && key match "faq.*" && hvor in $sider')
            .params({sider: LANDINGSSIDER})
            .defaultOrdering([{field: 'rekkefolge', direction: 'asc'}])
            .initialValueTemplates([]),
        ),
      ]),
  )

// «Bilder på nettsiden» samler alle bildene, også de som har en plass fra før (karusellene, restaurantene
// og presseomtalene), så Viktor finner alle bildene på ett sted (26.11.2026).
const bilder = (S: StructureBuilder) =>
  S.listItem().title('Bilder på nettsiden').id('bilder').child(
    S.list()
      .title('Bilder på nettsiden')
      .items([
        ...SITE_IMAGE_AREAS.map((omrade) =>
          S.listItem().title(omrade).child(
            S.documentTypeList('siteImage')
              .title(omrade)
              .filter('_type == "siteImage" && omrade == $omrade')
              .params({omrade})
              .defaultOrdering([{field: 'rekkefolge', direction: 'asc'}])
              .initialValueTemplates([]),
          ),
        ),
        S.divider(),
        karuseller(S),
        maten(S),
        omOss(S),
        privateRom(S),
        S.listItem().title('Restaurantene: toppbilde, om-bilde, galleri og menybilde').child(S.documentTypeList('venue').title('Restauranter')),
        S.listItem().title('Presseomtaler').child(S.documentTypeList('pressItem').title('Presseomtaler').defaultOrdering([{field: 'order', direction: 'asc'}])),
        S.listItem().title('Blogginnlegg').child(S.documentTypeList('post').title('Blogginnlegg').defaultOrdering([{field: 'publishedAt', direction: 'desc'}])),
      ]),
  )

// «Rediger på siden» (Presentation, 08.12.2026): Viktor ser kverneriet.no inne i Studio, klikker på en tekst eller et
// bilde, og feltet åpnes til høyre. Siden er statisk og viser det som er publisert: en endring synes etter Publish og
// et nytt bygg (omtrent ett minutt). Koblingene står på elementene (data-sanity, se redigering.js og kv.kilde()).
// Lokalt peker forhåndsvisningen på localhost:4173, se .env.development.
// Sanity bytter ut process.env.SANITY_STUDIO_* når Studio bygges. Typen under er bare for TypeScript.
declare const process: {env: Record<string, string | undefined>}
const NETTSIDE = process.env.SANITY_STUDIO_PREVIEW_URL || 'https://kverneriet.no'
const RESTAURANTER = ['majorstua', 'solli', 'tonsberg']

// Hvilket dokument som åpnes ved siden av når man går til en side
const hoveddokumenter = defineDocuments([
  {route: '/', filter: '_id == "frontCarousels"'},
  ...LANDING_PAGES.map((p) => ({route: `/${p.value}/`, filter: `_id == "landing-${p.value}"`})),
  ...RESTAURANTER.flatMap((r) => [
    {route: `/${r}/menu/`, filter: `_id == "menu-${r}"`},
    {route: `/${r}/`, filter: `_id == "venue-${r}"`},
  ]),
  {route: '/om/', filter: '_id == "aboutPage"'},
  {route: '/maten/', filter: '_id == "matenPage"'},
  {route: '/packages/', filter: '_id == "packagesPage"'},
  {route: '/private-rom/', filter: '_id == "privateRooms"'},
  {route: '/meny/', filter: '_id == "menuPdfs"'},
  {route: '/blogg/:slug/', filter: '_type == "post" && slug.current == $slug'},
])

// «Brukt på»: lenker til sidene der et dokument vises. For tekstene og bildene står det i feltet hvor eller side.
const lenke = (href: string): DocumentLocation => ({title: href === '/' ? 'Forsiden' : href, href})
const fraHvor = (hvor?: string): DocumentLocation[] =>
  (hvor || '')
    .split(/,\s*|\s+og\s+/)
    .map((t) => t.trim())
    .map((t) => (t === 'Forsiden' ? '/' : t))
    .filter((t) => t.startsWith('/'))
    .map(lenke)
const steder = {
  siteText: defineLocations({
    select: {hvor: 'hvor'},
    resolve: (doc) =>
      doc?.hvor === 'Alle sider'
        ? {message: 'Teksten står på alle sidene. En endring gjelder hele nettsiden.', tone: 'caution' as const}
        : doc?.hvor === 'I skjemaer og meldinger'
          ? {message: 'Teksten står i bestillingsvinduet og skjemaene.', tone: 'caution' as const}
          : {locations: fraHvor(doc?.hvor)},
  }),
  siteImage: defineLocations({
    select: {side: 'side'},
    resolve: (doc) => ({locations: doc?.side ? [lenke(String(doc.side).replace(/^kverneriet\.no/, '') || '/')] : []}),
  }),
  landingPage: defineLocations({
    select: {id: '_id'},
    resolve: (doc) => ({locations: doc?.id ? [lenke(`/${String(doc.id).replace(/^(drafts\.)?landing-/, '')}/`)] : []}),
  }),
  venue: defineLocations({
    select: {slug: 'slug'},
    resolve: (doc) => ({locations: doc?.slug ? [lenke(`/${doc.slug}/`), lenke(`/${doc.slug}/menu/`)] : []}),
  }),
  menu: defineLocations({
    select: {slug: 'venue.slug'},
    resolve: (doc) => ({locations: doc?.slug ? [lenke(`/${doc.slug}/menu/`)] : []}),
  }),
  post: defineLocations({
    select: {slug: 'slug.current'},
    resolve: (doc) => ({locations: doc?.slug ? [lenke(`/blogg/${doc.slug}/`), lenke('/blogg/')] : []}),
  }),
  frontCarousels: defineLocations({locations: [lenke('/')]}),
  aboutPage: defineLocations({locations: [lenke('/om/')]}),
  matenPage: defineLocations({locations: [lenke('/maten/'), lenke('/')]}),
  packagesPage: defineLocations({locations: [lenke('/packages/')]}),
  privateRooms: defineLocations({locations: [lenke('/julebord/'), lenke('/private-rom/')]}),
  siteSettings: defineLocations({message: 'Innstillingene brukes på alle sidene.', tone: 'caution'}),
}

// Studio for kverneriet.com. Innholdet her bygges til statiske sider av tools/fetch_sanity.py + tools/build.py.
export default defineConfig({
  name: 'default',
  title: 'Kverneriet',
  projectId: 'u0hod2sg',
  dataset: 'production',
  plugins: [
    // Først, så Studio åpner her
    presentationTool({
      name: 'rediger',
      title: 'Rediger på siden',
      // Ingen allowOrigins: Presentation stoler da bare på opprinnelsen til previewUrl (kverneriet.no, lokalt localhost:4173)
      previewUrl: NETTSIDE,
      resolve: {mainDocuments: hoveddokumenter, locations: steder},
    }),
    structureTool({
      // Blogginnlegg får en «Forhåndsvisning»-fane ved siden av skjemaet. Nettsiden er statisk
      // og kan ikke vise utkast, så Studioet tegner innlegget selv. Se preview/postHtml.ts.
      defaultDocumentNode: (S, {schemaType}) =>
        schemaType === 'post'
          ? S.document().views([S.view.form().title('Rediger'), S.view.component(PostPreview).title('Forhåndsvisning')])
          : S.document(),
      structure: (S) =>
        S.list()
          .title('Innhold')
          .items([
            S.listItem().title('Tekster på nettsiden').child(
              S.list()
                .title('Tekster på nettsiden')
                .items([
                  karuseller(S),
                  S.divider(),
                  S.listItem().title('Endrede tekster').child(
                    S.documentTypeList('siteText').title('Endrede tekster').filter('_type == "siteText" && (defined(no) || defined(en)) && omrade != "Annet"').initialValueTemplates([]),
                  ),
                  S.divider(),
                  ...SITE_TEXT_AREAS.map((omrade) =>
                    omrade === 'Landingssider' ? landingssider(S) : omrade === 'Om og kontakt' ? omOgKontakt(S) : omrade === 'Maten' ? matenTekster(S) : S.listItem().title(omrade).child(
                      S.documentTypeList('siteText')
                        .title(omrade)
                        .filter('_type == "siteText" && omrade == $omrade')
                        .params({omrade})
                        .defaultOrdering([{field: 'rekkefolge', direction: 'asc'}])
                        .initialValueTemplates([]),
                    ),
                  ),
                ]),
            ),
            bilder(S),
            karuseller(S),
            maten(S),
            omOss(S),
            selskapsmenyer(S),
            privateRom(S),
            S.divider(),
            S.listItem().title('Restauranter').child(S.documentTypeList('venue').title('Restauranter')),
            menyer(S),
            pdfer(S),
            S.divider(),
            S.listItem().title('Blogg').child(S.documentTypeList('post').title('Blogginnlegg').defaultOrdering([{field: 'publishedAt', direction: 'desc'}])),
            S.listItem().title('Presseomtaler').child(S.documentTypeList('pressItem').title('Presseomtaler').defaultOrdering([{field: 'order', direction: 'asc'}])),
            S.listItem().title('Spørsmål og svar').child(S.documentTypeList('faqItem').title('Spørsmål og svar')),
            landingssider(S),
            S.divider(),
            S.listItem().title('Innstillinger').id('siteSettings').child(S.document().schemaType('siteSettings').documentId('siteSettings')),
          ]),
    }),
    visionTool(),
  ],
  schema: {
    types: schemaTypes,
    templates: (prev) => prev.filter((t) => !['siteSettings', 'siteText', 'siteImage', 'frontCarousels', 'menuPdfs', 'privateRooms', 'landingPage', 'aboutPage', 'packagesPage', 'matenPage'].includes(t.schemaType)),
  },
  document: {
    actions: (prev, {schemaType}) => (['siteSettings', 'siteText', 'siteImage', 'frontCarousels', 'menuPdfs', 'privateRooms', 'landingPage', 'aboutPage', 'packagesPage', 'matenPage'].includes(schemaType) ? prev.filter((a) => !['unpublish', 'delete', 'duplicate'].includes(a.action || '')) : prev),
  },
})
