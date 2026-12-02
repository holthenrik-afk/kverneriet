import {allergenCode, barHours, specialHours, carouselCard, craftItem, fact, kitchenHours, localizedString, localizedText, menuAddon, menuItem, menuSection, packageItem, photo, richText} from './objects'
import {aboutChapter, aboutPage, matKort, matenPage, faqItem, frontCarousels, landingPage, menu, menuPdfs, packagesPage, post, pressItem, privateRoom, privateRooms, siteImage, siteSettings, siteText, venue} from './documents'

export const schemaTypes = [
  // objekter
  kitchenHours, barHours, specialHours, localizedText, localizedString, photo, menuItem, menuAddon, menuSection, packageItem, allergenCode, craftItem, carouselCard, fact, richText, privateRoom, aboutChapter, matKort,
  // dokumenter
  siteSettings, frontCarousels, venue, menu, pressItem, faqItem, post, landingPage, siteText, siteImage, menuPdfs, privateRooms, aboutPage, packagesPage, matenPage,
]
