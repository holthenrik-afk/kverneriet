import {allergenCode, barHours, specialHours, carouselCard, craftItem, fact, kitchenHours, localizedString, localizedText, menuAddon, menuItem, menuSection, packageItem, photo, richText} from './objects'
import {faqItem, frontCarousels, landingPage, menu, post, pressItem, siteImage, siteSettings, siteText, venue} from './documents'

export const schemaTypes = [
  // objekter
  kitchenHours, barHours, specialHours, localizedText, localizedString, photo, menuItem, menuAddon, menuSection, packageItem, allergenCode, craftItem, carouselCard, fact, richText,
  // dokumenter
  siteSettings, frontCarousels, venue, menu, pressItem, faqItem, post, landingPage, siteText, siteImage,
]
