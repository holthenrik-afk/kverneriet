import {defineField, defineType} from 'sanity'

const VENUE_SLUGS = [
  {title: 'Majorstua', value: 'majorstua'},
  {title: 'Solli', value: 'solli'},
  {title: 'Tønsberg', value: 'tonsberg'},
]

export const siteSettings = defineType({
  name: 'siteSettings',
  title: 'Innstillinger',
  type: 'document',
  groups: [
    {name: 'contact', title: 'Kontakt', default: true},
    {name: 'hero', title: 'Forsiden'},
    {name: 'story', title: 'Kort om Kverneriet'},
    {name: 'craft', title: 'Slik jobber vi'},
    {name: 'allergens', title: 'Allergener'},
    {name: 'blog', title: 'Blogg'},
  ],
  fields: [
    defineField({name: 'name', title: 'Navn', type: 'string', initialValue: 'Kverneriet', group: 'contact'}),
    defineField({name: 'legalName', title: 'Juridisk navn', type: 'string', group: 'contact'}),
    defineField({name: 'telephone', title: 'Telefon (E.164, f.eks. +4790600333)', type: 'string', group: 'contact'}),
    defineField({name: 'telephoneDisplay', title: 'Telefon slik det vises', type: 'string', group: 'contact'}),
    defineField({name: 'email', title: 'E-post (generell)', type: 'string', group: 'contact'}),
    defineField({name: 'giftcard', title: 'Gavekort-URL', type: 'url', group: 'contact'}),
    defineField({name: 'founded', title: 'Grunnlagt (år)', type: 'string', group: 'contact'}),
    defineField({
      name: 'sameAs',
      title: 'Sosiale profiler (Facebook, Instagram, TikTok, Google Business)',
      type: 'array',
      of: [{type: 'url'}],
      group: 'contact',
    }),
    defineField({name: 'priceRange', title: 'Prisnivå (tekst)', type: 'string', description: 'F.eks. «kr 84–369»', group: 'contact'}),
    defineField({name: 'deliveryMarkup', title: 'Påslag hjemlevering (tekst)', type: 'string', description: 'F.eks. «15–20 %»', group: 'contact'}),
    defineField({name: 'packagesNote', title: 'Regel for selskap', type: 'string', hidden: true}),
    defineField({name: 'packages', title: 'Matpakker', type: 'array', of: [{type: 'packageItem'}], hidden: true,
      description: 'Står på /packages/, i bookingskjemaet og på selskapssidene. Dra for å endre rekkefølgen.'}),
    defineField({name: 'kidsPrice', title: 'Barnemeny fra (kr)', type: 'number', hidden: true,
      description: 'Prisen på den billigste barnemenyen. Står som «Barnemeny fra 99 kr» på /packages/, i bookingskjemaet og i spørsmål og svar.',
      validation: (r) => r.required().min(1)}),
    // Brukes ikke på nettsiden lenger (27.11.2026). Skjult, men verdien står i datasettet.
    defineField({name: 'kidsNote', title: 'Merknad barnemeny', type: 'string', hidden: true}),
    defineField({name: 'heroSub', title: 'Den lille linjen over overskriften på forsiden', description: 'Står over «Handcrafted burgers». Brukes også av Google, så «burgerrestaurant» og stedene bør være med.', type: 'localizedString', group: 'hero'}),
    defineField({name: 'heroLede', title: 'Ingress i toppen av forsiden', type: 'localizedText', group: 'hero'}),
    defineField({name: 'brandStory', title: 'Kort om Kverneriet (brukes i søk og AI-svar)', type: 'localizedText', group: 'story',
      description: 'Teksten og bildene på /om/ endres under «Om oss (/om/)» i menyen til venstre.'}),
    // Tittelen og de to overskriftene i «Slik jobber vi» endres nå under Tekster på nettsiden → Forsiden, der resten av
    // forsiden ligger (Viktor 23.11.2026). Feltene her er standardteksten og står igjen så den ikke forsvinner.
    defineField({name: 'aboutTitle', title: 'Tittel på om-seksjonen (forsiden)', type: 'localizedString', group: 'story', readOnly: true,
      description: 'Endres under Tekster på nettsiden → Forsiden.'}),
    // Brødteksten på /om/ ligger i dokumentet «Om oss (/om/)» fra 02.12.2026. Avsnittene her brukes bare hvis det dokumentet mangler.
    defineField({name: 'aboutParagraphs', title: 'Om Kverneriet – avsnitt (gammel versjon)', type: 'array', of: [{type: 'localizedText'}], group: 'story', hidden: true}),
    defineField({name: 'craftEyebrow', title: 'Liten linje over «Slik jobber vi»', type: 'localizedString', group: 'craft', readOnly: true,
      description: 'Endres under Tekster på nettsiden → Forsiden. Kortene på /maten/ og de tre faktaene på forsiden endres under «Maten (/maten/)» i menyen til venstre.'}),
    defineField({name: 'craftTitle', title: 'Tittel på seksjonen', type: 'localizedString', group: 'craft', readOnly: true,
      description: 'Endres under Tekster på nettsiden → Forsiden.'}),
    // Kortene ligger i dokumentet «Maten (/maten/)» fra 02.12.2026. Feltet her brukes bare hvis det dokumentet mangler.
    defineField({name: 'craftItems', title: 'Kort (gammel versjon)', type: 'array', of: [{type: 'craftItem'}], group: 'craft', hidden: true,
      description: 'Kortene på /maten/. De tre første står også på forsiden.'}),
    defineField({name: 'blogTitle', title: 'Tittel på bloggsiden', type: 'localizedString', group: 'blog'}),
    defineField({name: 'blogIntro', title: 'Innledning på bloggsiden', type: 'localizedText', group: 'blog'}),
    defineField({
      name: 'allergenKey',
      title: 'Allergen-nøkkel (koder brukt i menyene)',
      type: 'array',
      of: [{type: 'allergenCode'}],
      group: 'allergens',
    }),
  ],
  preview: {prepare: () => ({title: 'Innstillinger'})},
})

// Karusellene på forsiden (Viktor 23.11.2026): kortene dras i den rekkefølgen de skal stå.
// Tekstene på kortene ligger her og ikke under Tekster på nettsiden, så hvert kort har ett sted.
export const frontCarousels = defineType({
  name: 'frontCarousels',
  title: 'Karusellene på forsiden',
  type: 'document',
  fields: [
    defineField({
      name: 'storyCards',
      title: 'Første karusell',
      description: 'Under «Dagen hos Kverneriet» (i dag «Hva skjer\'a?»). Dra kortene for å bytte rekkefølge. Overskriften over karusellen endrer du under Tekster på nettsiden → Forsiden.',
      type: 'array',
      of: [{type: 'carouselCard'}],
      validation: (r) => r.min(1),
    }),
    defineField({
      name: 'occasionCards',
      title: 'Andre karusell',
      description: 'Under restaurantene (i dag «Noe på gang?»). Dra kortene for å bytte rekkefølge.',
      type: 'array',
      of: [{type: 'carouselCard'}],
      validation: (r) => r.min(1),
    }),
  ],
  preview: {prepare: () => ({title: 'Karusellene på forsiden'})},
})

export const venue = defineType({
  name: 'venue',
  title: 'Restaurant',
  type: 'document',
  groups: [
    {name: 'basic', title: 'Grunnlag', default: true},
    {name: 'hours', title: 'Åpningstider'},
    {name: 'booking', title: 'Booking og take-away'},
    {name: 'content', title: 'Tekst og bilder'},
  ],
  fields: [
    defineField({name: 'slug', title: 'Nøkkel', type: 'string', options: {list: VENUE_SLUGS}, validation: (r) => r.required(), group: 'basic', readOnly: true}),
    defineField({name: 'name', title: 'Kortnavn', type: 'string', validation: (r) => r.required(), group: 'basic'}),
    defineField({name: 'fullName', title: 'Fullt navn', type: 'string', validation: (r) => r.required(), group: 'basic'}),
    defineField({name: 'city', title: 'By', type: 'string', validation: (r) => r.required(), group: 'basic'}),
    defineField({name: 'area', title: 'Område', type: 'string', description: 'F.eks. Majorstuen, Solli plass, Kaldnes', group: 'basic'}),
    defineField({name: 'areaCues', title: 'Stedsord (for søk)', type: 'array', of: [{type: 'string'}], options: {layout: 'tags'}, group: 'basic'}),
    defineField({name: 'since', title: 'Åpnet (år)', type: 'string', group: 'basic'}),
    defineField({name: 'tagline', title: 'Tagline (engelsk merkevarelinje)', type: 'string', group: 'basic'}),
    defineField({
      name: 'address',
      title: 'Adresse',
      type: 'object',
      group: 'basic',
      fields: [
        defineField({name: 'street', title: 'Gate', type: 'string', validation: (r) => r.required()}),
        defineField({name: 'postalCode', title: 'Postnummer', type: 'string', validation: (r) => r.required()}),
        defineField({name: 'city', title: 'Poststed', type: 'string', validation: (r) => r.required()}),
      ],
    }),
    defineField({name: 'geo', title: 'Kartposisjon', type: 'geopoint', group: 'basic'}),
    defineField({
      name: 'maps',
      title: 'Kartlenker',
      type: 'object',
      group: 'basic',
      fields: [
        defineField({name: 'google', title: 'Google Maps', type: 'url'}),
        defineField({name: 'apple', title: 'Apple Maps', type: 'url'}),
      ],
    }),
    defineField({name: 'facebook', title: 'Facebook-side', type: 'url', group: 'basic'}),
    defineField({name: 'email', title: 'E-post', type: 'string', group: 'basic'}),
    defineField({name: 'kitchen', title: 'Kjøkkenet', type: 'array', of: [{type: 'kitchenHours'}], group: 'hours'}),
    defineField({name: 'bar', title: 'Baren stenger', type: 'array', of: [{type: 'barHours'}], group: 'hours'}),
    defineField({
      name: 'specialHours',
      title: 'Endrede åpningstider (jul, påske og helligdager)',
      description:
        'Dager med andre tider enn vanlig. De vises under åpningstidene på nettsiden fra 60 dager før, og forsvinner når dagen er passert. Google-profilen og Facebook må endres for seg.',
      type: 'array',
      of: [{type: 'specialHours'}],
      group: 'hours',
    }),
    defineField({name: 'lunch', title: 'Lunsj (tekst)', type: 'string', description: 'F.eks. «tirsdag–fredag fra 11.00»', group: 'hours'}),
    defineField({name: 'zenchef', title: 'Zenchef restaurant-id', type: 'string', group: 'booking'}),
    defineField({name: 'groupThreshold', title: 'Online booking for inntil (personer)', type: 'number', group: 'booking'}),
    defineField({
      name: 'channels',
      title: 'Take-away-kanaler',
      type: 'object',
      group: 'booking',
      fields: [
        defineField({name: 'pickup', title: 'Hent selv (OrderX)', type: 'url'}),
        defineField({name: 'wolt', title: 'Wolt', type: 'url'}),
        defineField({name: 'foodora', title: 'Foodora', type: 'url'}),
      ],
    }),
    // Flyttet til dokumentet «Drikkemeny og barnemeny (PDF)» (menuPdfs) 27.11.2026. Feltene er skjult, og nettsiden
    // leser dem bare hvis det dokumentet mangler.
    defineField({name: 'drinksPdf', title: 'Drikkemeny (PDF)', type: 'file', options: {accept: 'application/pdf'}, hidden: true, readOnly: true}),
    defineField({name: 'kidsPdf', title: 'Barnemeny (PDF)', type: 'file', options: {accept: 'application/pdf'}, hidden: true, readOnly: true}),
    defineField({name: 'heroImage', title: 'Toppbilde', type: 'photo', group: 'content'}),
    defineField({name: 'heroSub', title: 'Undertekst i toppen', type: 'localizedString', group: 'content'}),
    defineField({name: 'slogan', title: 'Slagord', type: 'localizedString', group: 'content'}),
    defineField({name: 'about1', title: 'Om restauranten – avsnitt 1', type: 'localizedText', group: 'content'}),
    defineField({name: 'about2', title: 'Om restauranten – avsnitt 2', type: 'localizedText', group: 'content'}),
    defineField({name: 'aboutImage', title: 'Bilde ved om-teksten', type: 'photo', group: 'content'}),
    defineField({name: 'gallery', title: 'Galleri', type: 'array', of: [{type: 'photo'}], group: 'content'}),
    defineField({name: 'menuPhoto', title: 'Bilde på menysiden', type: 'photo', group: 'content'}),
  ],
  preview: {select: {title: 'fullName', subtitle: 'address.street', media: 'heroImage'}},
})

export const menu = defineType({
  name: 'menu',
  title: 'Meny',
  type: 'document',
  fields: [
    defineField({name: 'venue', title: 'Restaurant', type: 'reference', to: [{type: 'venue'}], validation: (r) => r.required()}),
    defineField({name: 'updated', title: 'Sist oppdatert', type: 'date'}),
    defineField({name: 'sections', title: 'Seksjoner', type: 'array', of: [{type: 'menuSection'}]}),
  ],
  preview: {select: {title: 'venue.fullName', sections: 'sections'}, prepare: ({title, sections}) => ({title: `Meny – ${title}`, subtitle: `${(sections || []).length} seksjoner`})},
})

export const pressItem = defineType({
  name: 'pressItem',
  title: 'Presseomtale',
  type: 'document',
  fields: [
    defineField({name: 'key', title: 'Nøkkel', type: 'slug', description: 'Kort id, f.eks. db_2020', validation: (r) => r.required()}),
    defineField({
      name: 'outlet',
      title: 'Avis',
      type: 'string',
      options: {
        list: [
          {title: 'Dagbladet', value: 'dagbladet'},
          {title: 'Finansavisen', value: 'finansavisen'},
          {title: 'VG / Godt.no', value: 'vg'},
          {title: 'Aftenposten', value: 'aftenposten'},
          {title: 'Dagens Næringsliv', value: 'dn'},
          {title: 'Dagsavisen', value: 'dagsavisen'},
          {title: 'Nettavisen', value: 'nettavisen'},
          {title: 'Tønsbergs Blad', value: 'tb'},
          {title: 'Mer av Oslo', value: 'meravoslo'},
          {title: 'Østlands-Posten', value: 'op'},
        ],
      },
      validation: (r) => r.required(),
    }),
    defineField({name: 'title', title: 'Tittel', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'date', title: 'Dato', type: 'date', validation: (r) => r.required()}),
    defineField({name: 'url', title: 'Lenke til artikkelen', type: 'url', validation: (r) => r.required()}),
    defineField({name: 'rating', title: 'Terningkast', type: 'string', description: '«6/6», «21/25» eller tomt'}),
    defineField({name: 'quote', title: 'Sitat (ordrett)', type: 'text', rows: 3, validation: (r) => r.required()}),
    defineField({
      name: 'venue',
      title: 'Gjelder',
      type: 'string',
      options: {list: [...VENUE_SLUGS, {title: 'Generelt', value: 'generelt'}]},
      validation: (r) => r.required(),
    }),
    defineField({name: 'photo', title: 'Bilde på kortet', type: 'photo'}),
    defineField({name: 'featured', title: 'Vis på forsiden', type: 'boolean', initialValue: true}),
    defineField({name: 'order', title: 'Rekkefølge', type: 'number'}),
  ],
  orderings: [{title: 'Rekkefølge', name: 'order', by: [{field: 'order', direction: 'asc'}]}],
  preview: {select: {title: 'title', subtitle: 'outlet', media: 'photo'}},
})

export const faqItem = defineType({
  name: 'faqItem',
  title: 'Spørsmål og svar',
  type: 'document',
  fields: [
    defineField({
      name: 'page',
      title: 'Vises på',
      type: 'string',
      options: {
        list: [
          {title: 'Forsiden', value: 'index'},
          ...VENUE_SLUGS,
          {title: 'Take-away', value: 'takeaway'},
          {title: 'Lunsj', value: 'lunsj'},
          {title: 'Julebord', value: 'julebord'},
          {title: 'Selskap', value: 'selskap'},
          {title: 'Late night', value: 'late-night'},
        ],
      },
      validation: (r) => r.required(),
    }),
    defineField({name: 'question', title: 'Spørsmål', type: 'localizedString', validation: (r) => r.required()}),
    defineField({name: 'answer', title: 'Svar', type: 'localizedText', validation: (r) => r.required()}),
    defineField({name: 'order', title: 'Rekkefølge', type: 'number'}),
  ],
  preview: {select: {title: 'question.no', subtitle: 'page'}},
})

export const post = defineType({
  name: 'post',
  title: 'Blogginnlegg',
  type: 'document',
  fields: [
    defineField({name: 'title', title: 'Tittel', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'slug', title: 'URL-navn', type: 'slug', options: {source: 'title', maxLength: 80}, validation: (r) => r.required()}),
    defineField({name: 'publishedAt', title: 'Publisert', type: 'datetime', validation: (r) => r.required()}),
    defineField({name: 'excerpt', title: 'Ingress', type: 'text', rows: 3, description: 'Vises i listen og i søkeresultater (maks 155 tegn)', validation: (r) => r.max(160)}),
    defineField({name: 'mainImage', title: 'Hovedbilde', type: 'photo'}),
    defineField({name: 'body', title: 'Innhold', type: 'richText', validation: (r) => r.required()}),
    defineField({name: 'author', title: 'Skrevet av', type: 'string'}),
    defineField({name: 'venue', title: 'Gjelder restaurant (valgfritt)', type: 'string', options: {list: VENUE_SLUGS}}),
    defineField({name: 'seoTitle', title: 'SEO-tittel (valgfritt, maks 60 tegn)', type: 'string', validation: (r) => r.max(60)}),
  ],
  orderings: [{title: 'Nyeste først', name: 'newest', by: [{field: 'publishedAt', direction: 'desc'}]}],
  preview: {select: {title: 'title', subtitle: 'publishedAt', media: 'mainImage'}},
})

// Landingssidene i samme rekkefølge som kv.LANDING_SLUGS i tools/kv.py.
export const LANDING_PAGES = [
  {title: 'Lunsj', value: 'lunsj'}, {title: 'Middag', value: 'middag'}, {title: 'Julebord', value: 'julebord'}, {title: 'Selskap', value: 'selskap'},
  {title: 'Cocktails', value: 'cocktails'}, {title: 'Late night', value: 'late-night'}, {title: 'Fries', value: 'fries'}, {title: 'Soft serve', value: 'soft-serve'},
]

export const landingPage = defineType({
  name: 'landingPage',
  title: 'Landingsside',
  type: 'document',
  fields: [
    defineField({
      name: 'slug',
      title: 'Side',
      type: 'string',
      options: {list: LANDING_PAGES},
      validation: (r) => r.required(),
      readOnly: true,
    }),
    defineField({name: 'seoTitle', title: 'SEO-tittel (maks 60)', type: 'string', validation: (r) => r.max(60)}),
    defineField({name: 'seoDescription', title: 'SEO-beskrivelse (maks 155)', type: 'text', rows: 3, validation: (r) => r.max(155)}),
    defineField({name: 'eyebrow', title: 'Liten linje over tittelen', type: 'string', description: 'Står over den store tittelen øverst på siden.'}),
    defineField({name: 'h1', title: 'Tittel', type: 'string', description: 'Den store tittelen øverst på siden.'}),
    defineField({name: 'sub', title: 'Undertekst i toppen', type: 'text', rows: 2, description: 'Teksten under tittelen øverst på siden.'}),
    // Toppbildet byttes under «Bilder på nettsiden» (26.11.2026). Feltet vises bare hvis noen har fylt det ut fra før.
    defineField({name: 'heroImage', title: 'Toppbilde', type: 'photo', hidden: ({document}) => !document?.heroImage,
      description: 'Bytt toppbildet under Bilder på nettsiden → Landingssidene i stedet.'}),
    defineField({name: 'sectionEyebrow', title: 'Liten linje over mellomtittel', type: 'string'}),
    defineField({name: 'h2', title: 'Mellomtittel', type: 'string', description: 'Tittelen over brødteksten, f.eks. «Derfor bruker vi tre dager på en pommes frites» på Fries.'}),
    defineField({name: 'body', title: 'Brødtekst', type: 'richText', description: 'Avsnittene under mellomtittelen.'}),
    defineField({name: 'factsTitle', title: 'Tittel på faktakortet', type: 'string', description: 'Kortet ved siden av brødteksten, f.eks. «Godt å vite».'}),
    defineField({name: 'facts', title: 'Faktapunkter', type: 'array', of: [{type: 'fact'}]}),
    defineField({name: 'factsNote', title: 'Merknad under faktakortet', type: 'string'}),
  ],
  // Listen viser sidenavnet (Fries, Julebord …), ikke tittelen, så sidene er lette å finne (Viktor 27.11.2026).
  preview: {
    select: {slug: 'slug', h1: 'h1'},
    prepare: ({slug, h1}) => ({title: LANDING_PAGES.find((p) => p.value === slug)?.title || slug, subtitle: h1 ? `/${slug}/ · ${h1}` : `/${slug}/`}),
  },
})

// Områdene i «Tekster på nettsiden». tools/sanity_tekster.py bruker de samme navnene.
export const SITE_TEXT_AREAS = [
  'Forsiden', 'Maten', 'Meny og bunnlinje', 'Knapper', 'Booking og skjema', 'Restaurantsidene', 'Menysiden',
  'Take-away', 'Landingssider', 'Om og kontakt', 'Blogg', 'Spørsmål og svar', 'Personvern', 'Annet',
]

// {n} og {name} fylles inn av nettsiden, så de må bli stående i teksten.
// Samme regler som html_feil() i tools/site_texts.py. Bygget hopper over en tekst med feil HTML,
// så det er bedre å si fra her, før Viktor trykker Publish.
const TILLATTE = ['a', 'b', 'strong', 'em', 'i', 'br']
const htmlFeil = (verdi: string): string | null => {
  if (!verdi.includes('<')) return null
  const apne: string[] = []
  for (const m of verdi.matchAll(/<(\/?)([a-zA-Z0-9]+)([^<>]*)>/g)) {
    const [, slutt, navn, attr] = m
    const tag = navn.toLowerCase()
    if (!TILLATTE.includes(tag)) return `Taggen <${tag}> er ikke tillatt. Bruk bare lenker, fet og kursiv.`
    if (tag === 'br') continue
    if (slutt) {
      if (apne.pop() !== tag) return `</${tag}> står feil`
      continue
    }
    if (tag === 'a' && !/href="(\/|https?:\/\/|mailto:|tel:|#)/.test(attr)) return 'Lenken må begynne med /, https://, mailto: eller tel:'
    apne.push(tag)
  }
  if (verdi.replace(/<[^<>]*>/g, '').includes('<')) return 'En tagg er ikke lukket'
  return apne.length ? `<${apne[apne.length - 1]}> er ikke lukket` : null
}

const beholdPlassholdere = (standard: 'standardNo' | 'standardEn') => (verdi: string | undefined, ctx: {document?: Record<string, unknown>}) => {
  if (!verdi) return true
  const mangler = (String(ctx.document?.[standard] || '').match(/\{\w+\}/g) || []).filter((p) => !verdi.includes(p))
  if (mangler.length) return `Må inneholde ${mangler.join(' og ')}`
  return htmlFeil(verdi) || true
}

// Ett dokument per tekst, så Studio-søket finner teksten slik den står på siden.
// Dokumentene lages av tools/sanity_tekster.py. Tomt felt betyr at standardteksten brukes.
export const siteText = defineType({
  name: 'siteText',
  title: 'Tekst på nettsiden',
  type: 'document',
  fields: [
    defineField({name: 'hvor', title: 'Hvor teksten står', type: 'string', readOnly: true}),
    defineField({name: 'merknad', title: 'Merknad', type: 'string', readOnly: true, hidden: ({document}) => !document?.merknad}),
    defineField({name: 'standardNo', title: 'Standardtekst (brukes når «Ny tekst» er tom)', type: 'text', rows: 2, readOnly: true}),
    defineField({
      name: 'no',
      title: 'Ny tekst',
      type: 'text',
      rows: 3,
      description: 'Skriv den nye teksten og trykk Publish. Nettsiden oppdateres automatisk etterpå. Tøm feltet for å gå tilbake til teksten over.',
      validation: (r) => r.custom(beholdPlassholdere('standardNo')),
    }),
    defineField({name: 'standardEn', title: 'Engelsk standardtekst (brukes når «Ny engelsk tekst» er tom)', type: 'text', rows: 2, readOnly: true, hidden: ({document}) => Boolean(document?.fast)}),
    defineField({
      name: 'en',
      title: 'Ny engelsk tekst',
      type: 'text',
      rows: 3,
      description: 'Valgfritt. Står feltet tomt, beholdes den engelske teksten over.',
      hidden: ({document}) => Boolean(document?.fast),
      validation: (r) => r.custom(beholdPlassholdere('standardEn')),
    }),
    defineField({name: 'omrade', title: 'Område', type: 'string', readOnly: true, options: {list: SITE_TEXT_AREAS}, hidden: true}),
    defineField({name: 'rekkefolge', title: 'Rekkefølge', type: 'number', readOnly: true, hidden: true}),
    defineField({name: 'fast', title: 'Likt på norsk og engelsk', type: 'boolean', readOnly: true, hidden: true}),
    defineField({name: 'key', title: 'Teknisk nøkkel', type: 'string', readOnly: true, validation: (r) => r.required()}),
  ],
  preview: {
    select: {no: 'no', en: 'en', standardNo: 'standardNo', hvor: 'hvor'},
    prepare: ({no, en, standardNo, hvor}) => ({title: no || standardNo, subtitle: no || en ? `Endret · ${hvor}` : hvor}),
  },
})

// Områdene i «Bilder på nettsiden». tools/site_images.py bruker de samme navnene.
export const SITE_IMAGE_AREAS = ['Forsiden', 'Take-away', 'Landingssidene', 'Restaurantsidene', 'Om Kverneriet']

// Ett dokument per bilde som står i koden (Viktor 26.11.2026). Dokumentene lages av scripts/bilder.ts
// med bildet som står på nettsiden i dag, så Viktor ser hva han bytter. Er bildet urørt, bruker nettsiden
// filen den alltid har brukt. Se tools/site_images.py.
export const siteImage = defineType({
  name: 'siteImage',
  title: 'Bilde på nettsiden',
  type: 'document',
  fields: [
    defineField({name: 'hvor', title: 'Hvor bildet står', type: 'string', readOnly: true}),
    defineField({name: 'side', title: 'Side', type: 'string', readOnly: true}),
    defineField({
      name: 'photo',
      title: 'Bilde',
      type: 'photo',
      description:
        'Dra et nytt bilde inn her, eller trykk på ⋯ og velg Replace. Klikk på bildet og dra sirkelen for å velge hva som alltid skal synes når bildet beskjæres. Trykk Publish, så er det på nettsiden etter et par minutter. Fjerner du bildet, kommer det gamle tilbake.',
    }),
    defineField({name: 'omrade', title: 'Område', type: 'string', readOnly: true, options: {list: SITE_IMAGE_AREAS}, hidden: true}),
    defineField({name: 'rekkefolge', title: 'Rekkefølge', type: 'number', readOnly: true, hidden: true}),
    defineField({name: 'key', title: 'Teknisk nøkkel', type: 'string', readOnly: true, hidden: true, validation: (r) => r.required()}),
    // Bildet og alt-teksten som sto der da dokumentet ble laget. Er de like, endrer ikke nettsiden seg.
    defineField({name: 'standardRef', title: 'Bildet fra koden', type: 'string', readOnly: true, hidden: true}),
    defineField({name: 'standardAlt', title: 'Alt-teksten fra koden', type: 'string', readOnly: true, hidden: true}),
  ],
  preview: {
    select: {hvor: 'hvor', side: 'side', media: 'photo', ref: 'photo.asset._ref', standardRef: 'standardRef'},
    prepare: ({hvor, side, media, ref, standardRef}) => ({
      title: hvor,
      subtitle: ref && standardRef && ref !== standardRef ? `Byttet · ${side}` : !ref ? `Bildet fra koden · ${side}` : side,
      media,
    }),
  },
})

// Drikkemenyene og barnemenyen i PDF, samlet på ett sted under Menyer (Viktor 27.11.2026). Før lå de i en egen
// fane i hver restaurant, og der fant han dem ikke. Barnemenyen er én fil for alle tre restaurantene.
const pdfFelt = (name: string, title: string, description: string) =>
  defineField({name, title, type: 'file', options: {accept: 'application/pdf'}, description})

export const menuPdfs = defineType({
  name: 'menuPdfs',
  title: 'Drikkemeny og barnemeny (PDF)',
  type: 'document',
  fields: [
    pdfFelt('kidsPdf', 'Barnemeny (PDF), lik på alle tre restaurantene',
      'Last opp den nye barnemenyen og trykk Publish. Den vises på menysidene, på /meny/#barnemeny og i spørsmål og svar. Fjerner du filen, forsvinner knappene.'),
    pdfFelt('drinksMajorstua', 'Drikkemeny Majorstua (PDF)', 'Vises på /majorstua/, på menysiden for Majorstua og på /meny/#drikkemeny.'),
    pdfFelt('drinksSolli', 'Drikkemeny Solli (PDF)', 'Vises på /solli/, på menysiden for Solli og på /meny/#drikkemeny.'),
    pdfFelt('drinksTonsberg', 'Drikkemeny Tønsberg (PDF)', 'Vises på /tonsberg/, på menysiden for Tønsberg og på /meny/#drikkemeny.'),
  ],
  preview: {prepare: () => ({title: 'Drikkemeny og barnemeny (PDF)'})},
})

// Private rom (Chambre Séparée): én seksjon per restaurant med bilde og tekst, og en knapp som åpner skjemaet for
// større grupper på den restauranten (Viktor 27.11.2026). Siden ligger på /private-rom/ og bygges bare når
// «Vis siden på nettsiden» er slått på og minst ett rom har både bilde og tekst. Se build_private_rooms() i tools/build_info.py.
export const privateRoom = defineType({
  name: 'privateRoom',
  title: 'Rom',
  type: 'object',
  fields: [
    defineField({name: 'restaurant', title: 'Restaurant', type: 'string', options: {list: VENUE_SLUGS}, validation: (r) => r.required().error('Velg restaurant')}),
    defineField({name: 'title', title: 'Navn på rommet', type: 'localizedString', description: 'F.eks. «Chambre Séparée Solli».', validation: (r) => r.required()}),
    defineField({name: 'text', title: 'Tekst', type: 'localizedText', description: 'Om rommet: hvordan det ser ut, hva det passer til og hvor mange det er plass til.'}),
    defineField({name: 'photo', title: 'Bilde', type: 'photo'}),
    defineField({name: 'plasser', title: 'Antall plasser (valgfritt)', type: 'localizedString', description: 'Står under navnet, f.eks. «Inntil 16 gjester».'}),
  ],
  preview: {
    select: {title: 'title.no', restaurant: 'restaurant', media: 'photo', tekst: 'text.no'},
    prepare: ({title, restaurant, media, tekst}) => ({
      title,
      subtitle: [VENUE_SLUGS.find((v) => v.value === restaurant)?.title, !media || !tekst ? 'mangler bilde eller tekst, vises ikke' : ''].filter(Boolean).join(' · '),
      media,
    }),
  },
})

export const privateRooms = defineType({
  name: 'privateRooms',
  title: 'Private rom (Chambre Séparée)',
  type: 'document',
  fields: [
    defineField({
      name: 'vis',
      title: 'Vis siden på nettsiden',
      type: 'boolean',
      initialValue: false,
      description:
        'Slå på når tekst og bilder er klare, og trykk Publish. Siden kommer på kverneriet.no/private-rom/, og kortet «Chambre Séparée» på forsiden lenker dit. Rom uten bilde eller tekst vises ikke.',
    }),
    defineField({name: 'eyebrow', title: 'Liten linje over tittelen', type: 'localizedString'}),
    defineField({name: 'title', title: 'Tittel', type: 'localizedString', validation: (r) => r.required()}),
    defineField({name: 'intro', title: 'Ingress', type: 'localizedText'}),
    defineField({
      name: 'rooms',
      title: 'Rommene',
      type: 'array',
      of: [{type: 'privateRoom'}],
      description: 'Ett rom per restaurant. Dra for å bytte rekkefølge. Bildet og teksten bytter side for hvert rom.',
      validation: (r) => r.max(3),
    }),
    defineField({name: 'seoTitle', title: 'SEO-tittel (maks 60)', type: 'string', validation: (r) => r.max(60)}),
    defineField({name: 'seoDescription', title: 'SEO-beskrivelse (maks 155)', type: 'text', rows: 3, validation: (r) => r.max(155)}),
  ],
  preview: {select: {vis: 'vis'}, prepare: ({vis}) => ({title: 'Private rom (Chambre Séparée)', subtitle: vis ? 'Vises på /private-rom/' : 'Skjult på nettsiden'})},
})



// Om oss (/om/): historien i kapitler, hvert med eget bilde (Viktor 02.12.2026: fant ikke brødteksten, og ville ha
// historien med flere bilder). Ett dokument med alt som står på siden, så det er ett sted å lete.
export const aboutChapter = defineType({
  name: 'aboutChapter',
  title: 'Kapittel',
  type: 'object',
  fields: [
    defineField({name: 'title', title: 'Overskrift', type: 'localizedString',
      description: 'Kan stå tom på første kapittel, for da er sidetittelen overskriften.'}),
    defineField({name: 'text', title: 'Tekst', type: 'localizedText', validation: (r) => r.required(),
      description: 'Tom linje gir nytt avsnitt. *Stjerner rundt* en setning gjør den fet.'}),
    defineField({name: 'photo', title: 'Bilde', type: 'photo',
      description: 'Står ved siden av teksten og bytter side for hvert kapittel. Klikk på bildet og velg «Edit hotspot» for å velge hva som alltid skal synes.'}),
  ],
  preview: {
    select: {title: 'title.no', tekst: 'text.no', media: 'photo'},
    prepare: ({title, tekst, media}) => ({title: title || (tekst || '').split('\n')[0].slice(0, 70), subtitle: media ? '' : 'uten bilde', media}),
  },
})

export const aboutPage = defineType({
  name: 'aboutPage',
  title: 'Om oss (/om/)',
  type: 'document',
  fields: [
    defineField({name: 'title', title: 'Tittel', type: 'localizedString', validation: (r) => r.required(),
      description: 'Den store overskriften øverst, f.eks. «PICTURE THIS. GÖTEBORG, 2011.».'}),
    defineField({name: 'lede', title: 'Ingress', type: 'localizedText', description: 'Den første, litt større setningen under tittelen.'}),
    defineField({name: 'chapters', title: 'Kapitlene', type: 'array', of: [{type: 'aboutChapter'}],
      description: 'Historien, ett kapittel om gangen med eget bilde. Dra for å bytte rekkefølge. Under kapitlene kommer knappene til restaurantene.',
      validation: (r) => r.min(1).max(10)}),
    defineField({name: 'seoDescription', title: 'Beskrivelse i Google (maks 155 tegn)', type: 'text', rows: 3, validation: (r) => r.max(155),
      description: 'Teksten under lenken i søkeresultatene. Tom gir standardteksten.'}),
  ],
  preview: {select: {n: 'chapters'}, prepare: ({n}) => ({title: 'Om oss (/om/)', subtitle: `${(n || []).length} kapitler`})},
})

// Selskapsmenyene (/packages/) hadde egen fane i Innstillinger, der Viktor ikke fant dem (02.12.2026). Nå et eget
// dokument med punkt i menyen. Feltene i Innstillinger er skjult.
export const packagesPage = defineType({
  name: 'packagesPage',
  title: 'Selskapsmenyer (/packages/)',
  type: 'document',
  fields: [
    defineField({name: 'packages', title: 'Selskapsmenyene', type: 'array', of: [{type: 'packageItem'}], validation: (r) => r.required().min(1),
      description: 'Står på kverneriet.no/packages/, i bookingskjemaet for større grupper og på selskapssidene. Dra for å endre rekkefølgen.'}),
    defineField({name: 'kidsPrice', title: 'Barnemeny fra (kr)', type: 'number',
      description: 'Prisen på den billigste barnemenyen. Står som «Barnemeny fra 99 kr» på /packages/, i bookingskjemaet og i spørsmål og svar.',
      validation: (r) => r.required().min(1).integer()}),
    defineField({name: 'packagesNote', title: 'Regel for selskap', type: 'string',
      description: 'F.eks. «Selskap over 8 gjester (Tønsberg: over 7) velger én matpakke for hele bordet.»'}),
  ],
  preview: {select: {p: 'packages'}, prepare: ({p}) => ({title: 'Selskapsmenyer (/packages/)', subtitle: (p || []).map((x: {name?: string}) => x.name).filter(Boolean).join(', ')})},
})


// Maten (/maten/): overskriften, ingressen og kortene med stikkord, tittel, tekst, bilde og lenke (Viktor 02.12.2026: fant
// ikke tekstene og bildene). Kortene lå i Innstillinger → Slik jobber vi, og titlene og stikkordene under Tekster → Forsiden.
// De tre første kortene står også på forsiden, med stikkordet og tittelen.
const MAT_LENKER = [
  {title: 'Fries (/fries/)', value: 'fries'},
  {title: 'Soft serve (/soft-serve/)', value: 'soft-serve'},
  {title: 'Cocktails (/cocktails/)', value: 'cocktails'},
  {title: 'Late night (/late-night/)', value: 'late-night'},
  {title: 'Menyen (/meny/)', value: 'meny'},
  {title: 'Take-away (/takeaway/)', value: 'takeaway'},
  {title: 'Om oss (/om/)', value: 'om'},
]

export const matKort = defineType({
  name: 'matKort',
  title: 'Kort',
  type: 'object',
  fields: [
    defineField({name: 'stikkord', title: 'Stikkord', type: 'localizedString', validation: (r) => r.required(),
      description: 'Det lille ordet over tittelen, f.eks. «Burger» eller «Fries». På forsiden står det med store bokstaver over tittelen.'}),
    defineField({name: 'title', title: 'Tittel', type: 'localizedString', validation: (r) => r.required()}),
    defineField({name: 'text', title: 'Tekst', type: 'localizedText', validation: (r) => r.required()}),
    defineField({name: 'photo', title: 'Bilde', type: 'photo', validation: (r) => r.required(),
      description: 'Klikk på bildet og velg «Edit hotspot» for å velge hva som alltid skal synes.'}),
    defineField({name: 'lenke', title: 'Lenke under teksten (valgfritt)', type: 'string', options: {list: MAT_LENKER}}),
    defineField({name: 'lenketekst', title: 'Lenketekst', type: 'localizedString', description: 'F.eks. «Les om friesene». Står bare når du har valgt en lenke.',
      hidden: ({parent}) => !parent?.lenke}),
  ],
  preview: {select: {title: 'title.no', subtitle: 'stikkord.no', media: 'photo'}},
})

export const matenPage = defineType({
  name: 'matenPage',
  title: 'Maten (/maten/)',
  type: 'document',
  fields: [
    defineField({name: 'eyebrow', title: 'Liten linje over tittelen', type: 'localizedString'}),
    defineField({name: 'title', title: 'Tittel', type: 'localizedString', validation: (r) => r.required()}),
    defineField({name: 'lede', title: 'Ingress', type: 'localizedText', description: 'Tom linje gir nytt avsnitt.'}),
    defineField({name: 'cards', title: 'Kortene', type: 'array', of: [{type: 'matKort'}], validation: (r) => r.required().min(3),
      description: 'Ett kort per rad, og bildet bytter side for hvert kort. Dra for å bytte rekkefølge. De tre første står også på forsiden, med stikkordet og tittelen.'}),
  ],
  preview: {select: {n: 'cards'}, prepare: ({n}) => ({title: 'Maten (/maten/)', subtitle: `${(n || []).length} kort`})},
})
