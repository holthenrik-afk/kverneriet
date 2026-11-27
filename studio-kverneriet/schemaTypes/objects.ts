import {defineField, defineType} from 'sanity'

export const DAYS = [
  {title: 'Mandag', value: 'Monday'},
  {title: 'Tirsdag', value: 'Tuesday'},
  {title: 'Onsdag', value: 'Wednesday'},
  {title: 'Torsdag', value: 'Thursday'},
  {title: 'Fredag', value: 'Friday'},
  {title: 'Lørdag', value: 'Saturday'},
  {title: 'Søndag', value: 'Sunday'},
]

const time = (name: string, title: string) =>
  defineField({
    name,
    title,
    type: 'string',
    validation: (r) => [r.required().error('Skriv klokkeslettet, f.eks. 11:30'), r.regex(/^\d{2}:\d{2}$/, {name: 'klokkeslett', invert: false}).error('Skriv som 11:30')],
  })

export const kitchenHours = defineType({
  name: 'kitchenHours',
  title: 'Kjøkkentid',
  type: 'object',
  fields: [
    defineField({name: 'days', title: 'Dager', type: 'array', of: [{type: 'string'}], options: {list: DAYS}, validation: (r) => r.required().min(1).error('Velg minst én dag')}),
    time('opens', 'Åpner'),
    time('closes', 'Stenger'),
  ],
  preview: {
    select: {days: 'days', opens: 'opens', closes: 'closes'},
    prepare: ({days, opens, closes}) => ({title: `${(days || []).map((d: string) => DAYS.find((x) => x.value === d)?.title).join(', ')}`, subtitle: `${opens}–${closes}`}),
  },
})

export const barHours = defineType({
  name: 'barHours',
  title: 'Bartid',
  type: 'object',
  fields: [
    defineField({name: 'days', title: 'Dager', type: 'array', of: [{type: 'string'}], options: {list: DAYS}, validation: (r) => r.required().min(1).error('Velg minst én dag')}),
    time('closes', 'Stenger'),
  ],
  preview: {
    select: {days: 'days', closes: 'closes'},
    prepare: ({days, closes}) => ({title: `${(days || []).map((d: string) => DAYS.find((x) => x.value === d)?.title).join(', ')}`, subtitle: `til ${closes}`}),
  },
})

const DATO = (s?: string) => (s ? s.split('-').reverse().join('.') : '')

// Klokkeslett i en endret åpningstid. Skjules og sjekkes ikke når dagen er krysset av som stengt.
// Én custom-regel med egne meldinger: .error() på en kjede ville overstyrt meldingen fra custom.
const tid = (name: string, title: string, paakrevd: boolean, eksempel: string) =>
  defineField({
    name,
    title,
    type: 'string',
    hidden: ({parent}) => Boolean((parent as {closed?: boolean})?.closed),
    validation: (r) =>
      r.custom((v, ctx) => {
        if ((ctx.parent as {closed?: boolean})?.closed) return true
        if (!v) return paakrevd ? `Skriv klokkeslett, for eksempel ${eksempel}, eller kryss av for «Stengt hele dagen»` : true
        return /^\d{2}:\d{2}$/.test(String(v)) ? true : `Skriv som ${eksempel}`
      }),
  })

export const specialHours = defineType({
  name: 'specialHours',
  title: 'Endret åpningstid',
  type: 'object',
  fields: [
    defineField({name: 'from', title: 'Fra dato', type: 'date', options: {dateFormat: 'DD.MM.YYYY'}, validation: (r) => r.required().error('Velg dato')}),
    defineField({
      name: 'to',
      title: 'Til og med dato',
      type: 'date',
      options: {dateFormat: 'DD.MM.YYYY'},
      description: 'La stå tom hvis det bare gjelder én dag.',
      validation: (r) =>
        r.custom((to, ctx) => {
          const from = (ctx.parent as {from?: string})?.from
          return !to || !from || to >= from ? true : 'Til-datoen kan ikke være før fra-datoen'
        }),
    }),
    defineField({name: 'closed', title: 'Stengt hele dagen', type: 'boolean', initialValue: false}),
    tid('opens', 'Kjøkkenet åpner', true, '14:00'),
    tid('closes', 'Kjøkkenet stenger', true, '22:00'),
    {...tid('barCloses', 'Baren stenger (valgfritt)', false, '23:00'), description: 'La stå tom hvis dere ikke vil si noe om baren.'},
  ],
  preview: {
    select: {from: 'from', to: 'to', closed: 'closed', opens: 'opens', closes: 'closes', barCloses: 'barCloses'},
    prepare: ({from, to, closed, opens, closes, barCloses}) => ({
      title: to && to !== from ? `${DATO(from)} – ${DATO(to)}` : DATO(from),
      subtitle: closed ? 'Stengt' : `Kjøkkenet ${opens || '?'}–${closes || '?'}${barCloses ? `, baren til ${barCloses}` : ''}`,
    }),
  },
})

export const localizedText = defineType({
  name: 'localizedText',
  title: 'Tekst (norsk + engelsk)',
  type: 'object',
  fields: [
    defineField({name: 'no', title: 'Norsk', type: 'text', rows: 4, validation: (r) => r.required()}),
    defineField({name: 'en', title: 'Engelsk', type: 'text', rows: 4}),
  ],
})

export const localizedString = defineType({
  name: 'localizedString',
  title: 'Kort tekst (norsk + engelsk)',
  type: 'object',
  fields: [
    defineField({name: 'no', title: 'Norsk', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'en', title: 'Engelsk', type: 'string'}),
  ],
})

export const photo = defineType({
  name: 'photo',
  title: 'Bilde',
  type: 'image',
  options: {hotspot: true},
  fields: [
    defineField({name: 'alt', title: 'Alt-tekst (beskriv hva bildet viser)', type: 'string', validation: (r) => r.required()}),
  ],
})

export const menuItem = defineType({
  name: 'menuItem',
  title: 'Rett',
  type: 'object',
  fields: [
    defineField({name: 'name', title: 'Navn', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'price', title: 'Pris', type: 'string', description: 'Som på menyen, f.eks. «269.-» eller «190/295.-»', validation: (r) => r.required()}),
    defineField({name: 'description', title: 'Beskrivelse', type: 'text', rows: 3}),
    defineField({name: 'emphasis', title: 'Uthevet tillegg', type: 'string', description: 'F.eks. «Add a piece +45.»'}),
    defineField({name: 'quote', title: 'Sitat (valgfritt)', type: 'string'}),
    defineField({name: 'allergens', title: 'Allergener', type: 'array', of: [{type: 'string'}], options: {layout: 'tags'}, description: 'Koder fra allergen-nøkkelen, f.eks. E, H, M'}),
    defineField({name: 'maybeAllergens', title: 'Kan inneholde', type: 'array', of: [{type: 'string'}], options: {layout: 'tags'}}),
  ],
  preview: {select: {title: 'name', subtitle: 'price'}},
})

export const menuAddon = defineType({
  name: 'menuAddon',
  title: 'Tillegg / dip',
  type: 'object',
  fields: [
    defineField({name: 'name', title: 'Navn', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'note', title: 'Merknad', type: 'string'}),
    defineField({name: 'delta', title: 'Pris', type: 'string', description: '«+39.-», «35.-» eller «free»'}),
    defineField({name: 'allergens', title: 'Allergener', type: 'array', of: [{type: 'string'}], options: {layout: 'tags'}}),
  ],
  preview: {select: {title: 'name', subtitle: 'delta'}},
})

export const menuSection = defineType({
  name: 'menuSection',
  title: 'Menyseksjon',
  type: 'object',
  fields: [
    defineField({name: 'id', title: 'Ankernavn', type: 'slug', description: 'Brukes i lenker, f.eks. burgers', options: {source: 'title'}, validation: (r) => r.required()}),
    defineField({name: 'title', title: 'Tittel', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'intro', title: 'Innledning', type: 'text', rows: 2}),
    defineField({name: 'items', title: 'Retter', type: 'array', of: [{type: 'menuItem'}]}),
    defineField({name: 'upgradesTitle', title: 'Tittel på tillegg', type: 'string', description: 'F.eks. «Upgrades & Extras»'}),
    defineField({name: 'upgrades', title: 'Tillegg', type: 'array', of: [{type: 'menuAddon'}]}),
    defineField({name: 'dipsTitle', title: 'Tittel på dipper', type: 'string'}),
    defineField({name: 'dips', title: 'Dipper', type: 'array', of: [{type: 'menuAddon'}]}),
  ],
  preview: {select: {title: 'title', items: 'items'}, prepare: ({title, items}) => ({title, subtitle: `${(items || []).length} retter`})},
})

// Feltene under «Innhold» står på /packages/ (selskapsmenyene), som på kverneriet.com/packages.
// «Kort beskrivelse» brukes i bookingskjemaet, i spørsmål og svar og i søk og AI-svar.
const linjer = (name: string, title: string, description?: string, fieldset?: string) =>
  defineField({name, title, description, fieldset, type: 'array', of: [{type: 'string'}]})

export const packageItem = defineType({
  name: 'packageItem',
  title: 'Matpakke',
  type: 'object',
  fieldsets: [{name: 'en', title: 'Engelsk (valgfritt)', options: {collapsible: true, collapsed: true}}],
  fields: [
    defineField({name: 'name', title: 'Navn', type: 'string', description: 'F.eks. «Burger Package»', validation: (r) => r.required()}),
    defineField({name: 'price', title: 'Pris per person (kr)', type: 'number', validation: (r) => r.required()}),
    defineField({name: 'desc', title: 'Kort beskrivelse', type: 'text', rows: 3, description: 'Én–to setninger. Står i bookingskjemaet og i søk.'}),
    defineField({name: 'intro', title: 'Innledning på /packages/', type: 'text', rows: 3}),
    linjer('everyone', 'Alle får', 'Én linje per punkt, f.eks. «Valgfri 150 g-burger (ikke Fondue Cheeseburger Deluxe)»'),
    linjer('share', 'Bordet deler', 'Én linje per punkt, f.eks. «Thin cut fries – original og trøffel/persille»'),
    defineField({name: 'introEn', title: 'Innledning', type: 'text', rows: 3, fieldset: 'en'}),
    linjer('everyoneEn', 'Alle får', undefined, 'en'),
    linjer('shareEn', 'Bordet deler', undefined, 'en'),
  ],
  preview: {select: {title: 'name', price: 'price'}, prepare: ({title, price}) => ({title, subtitle: `${price} kr per person`})},
})

// Kortene i karusellene på forsiden. Rekkefølgen i listen er rekkefølgen på siden.
export const CARD_LINKS = [
  {title: 'Åpne booking', value: 'book'},
  {title: 'Åpne take-away-bestilling', value: 'order'},
  {title: 'Drikkemenyene (PDF)', value: 'drinks'},
  {title: 'Barnemenyene (PDF)', value: 'kids'},
  {title: 'Gavekort', value: 'giftcard'},
  {title: 'En side på nettsiden', value: 'side'},
  {title: 'Annen lenke', value: 'url'},
]
// Verdiene må finnes i kv.PAGES i tools/kv.py. En ukjent side lenker til forsiden. Private rom lenker til
// /selskap/ så lenge siden er skjult (tools/carousel.py).
export const CARD_PAGES = [
  {title: 'Private rom (Chambre Séparée)', value: 'private-rom'},
  {title: 'Lunsj', value: 'lunsj'},
  {title: 'Middag', value: 'middag'},
  {title: 'Late night', value: 'late-night'},
  {title: 'Cocktails og baren', value: 'cocktails'},
  {title: 'Julebord', value: 'julebord'},
  {title: 'Selskap og grupper', value: 'selskap'},
  {title: 'Selskapsmenyene (/packages/)', value: 'packages'},
  {title: 'Åpningstider', value: 'apningstider'},
  {title: 'Menyene', value: 'meny'},
  {title: 'Take-away', value: 'takeaway'},
  {title: 'Maten', value: 'maten'},
  {title: 'Fries', value: 'fries'},
  {title: 'Soft serve', value: 'soft-serve'},
  {title: 'Om Kverneriet', value: 'om'},
  {title: 'Kontakt', value: 'kontakt'},
  {title: 'Spørsmål og svar', value: 'sporsmal'},
  {title: 'Majorstua', value: 'majorstua'},
  {title: 'Solli', value: 'solli'},
  {title: 'Tønsberg', value: 'tonsberg'},
]

const lenkeType = (parent: unknown) => (parent as {lenke?: string})?.lenke

export const carouselCard = defineType({
  name: 'carouselCard',
  title: 'Kort',
  type: 'object',
  fields: [
    defineField({name: 'photo', title: 'Bilde', type: 'photo', validation: (r) => r.required().error('Velg et bilde')}),
    defineField({name: 'stikkord', title: 'Stikkord på bildet', type: 'localizedString', description: 'Den røde pillen nederst på bildet, f.eks. «Julebord» eller «8+ personer». Kan stå tom.'}),
    defineField({name: 'title', title: 'Overskrift', type: 'localizedString', validation: (r) => r.required()}),
    defineField({name: 'sub', title: 'Tekst', type: 'localizedText'}),
    defineField({name: 'lenketekst', title: 'Lenketekst', type: 'localizedString', description: 'F.eks. «Book bord» eller «Les mer om julebord». Står nederst på kortet.'}),
    defineField({
      name: 'lenke',
      title: 'Hva skjer når noen trykker på kortet?',
      type: 'string',
      options: {list: CARD_LINKS},
      initialValue: 'book',
      description: 'Drikke- og barnemenyene åpner en side med PDF-ene fra alle tre restaurantene. Last opp nye PDF-er under Menyer → Drikkemeny og barnemeny (PDF).',
      validation: (r) => r.required(),
    }),
    defineField({
      name: 'side',
      title: 'Side',
      type: 'string',
      options: {list: CARD_PAGES},
      hidden: ({parent}) => lenkeType(parent) !== 'side',
      validation: (r) => r.custom((v, ctx) => (lenkeType(ctx.parent) === 'side' && !v ? 'Velg en side' : true)),
    }),
    defineField({
      name: 'url',
      title: 'Lenke',
      type: 'url',
      description: 'Hele adressen, f.eks. https://docs.google.com/…',
      hidden: ({parent}) => lenkeType(parent) !== 'url',
      validation: (r) => r.custom((v, ctx) => (lenkeType(ctx.parent) === 'url' && !v ? 'Lim inn lenken' : true)),
    }),
  ],
  preview: {
    select: {title: 'title.no', stikkord: 'stikkord.no', lenke: 'lenke', side: 'side', media: 'photo'},
    prepare: ({title, stikkord, lenke, side, media}) => {
      const mal = lenke === 'side' ? CARD_PAGES.find((p) => p.value === side)?.title || 'side' : CARD_LINKS.find((l) => l.value === lenke)?.title
      return {title, subtitle: [stikkord, mal && `→ ${mal}`].filter(Boolean).join(' · '), media}
    },
  },
})

export const allergenCode = defineType({
  name: 'allergenCode',
  title: 'Allergenkode',
  type: 'object',
  fields: [
    defineField({name: 'code', title: 'Kode', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'name', title: 'Betydning', type: 'string', validation: (r) => r.required()}),
  ],
  preview: {select: {title: 'code', subtitle: 'name'}},
})

export const craftItem = defineType({
  name: 'craftItem',
  title: 'Håndverkskort',
  type: 'object',
  fields: [
    defineField({
      name: 'title',
      title: 'Tittel',
      type: 'localizedString',
      description: 'Endres under Tekster på nettsiden → Forsiden. Det endrer tittelen både på forsiden og på /maten/.',
      readOnly: true,
      validation: (r) => r.required(),
    }),
    defineField({name: 'body', title: 'Tekst', type: 'localizedText', validation: (r) => r.required()}),
    defineField({name: 'photo', title: 'Bilde', type: 'photo'}),
  ],
  preview: {select: {title: 'title.no', media: 'photo'}},
})

export const fact = defineType({
  name: 'fact',
  title: 'Faktapunkt',
  type: 'object',
  fields: [
    defineField({name: 'label', title: 'Etikett', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'text', title: 'Tekst', type: 'string', validation: (r) => r.required()}),
    defineField({name: 'href', title: 'Lenke (valgfritt)', type: 'string'}),
  ],
  preview: {select: {title: 'label', subtitle: 'text'}},
})

export const richText = defineType({
  name: 'richText',
  title: 'Tekst',
  type: 'array',
  of: [
    {
      type: 'block',
      styles: [
        {title: 'Avsnitt', value: 'normal'},
        {title: 'Mellomtittel', value: 'h2'},
        {title: 'Liten tittel', value: 'h3'},
        {title: 'Sitat', value: 'blockquote'},
      ],
      lists: [{title: 'Punktliste', value: 'bullet'}, {title: 'Nummerert', value: 'number'}],
      marks: {
        decorators: [{title: 'Fet', value: 'strong'}, {title: 'Kursiv', value: 'em'}],
        annotations: [
          {
            name: 'link',
            title: 'Lenke',
            type: 'object',
            fields: [defineField({name: 'href', title: 'URL', type: 'url', validation: (r) => r.uri({scheme: ['http', 'https', 'mailto', 'tel'], allowRelative: true})})],
          },
        ],
      },
    },
    {type: 'photo'},
  ],
})
