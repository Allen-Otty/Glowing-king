export const business = {
  name: 'Elfarm Agro Ventures',
  email: 'elfarmagroventures@gmail.com',
  location: 'Luanda, Vihiga County, Kenya',
  maps: 'https://www.google.com/maps/search/?api=1&query=Elfarm%20Agro%20Ventures%20Luanda%20Vihiga%20Kenya'
}
export function enquiryLink(subject: string, message = '') {
  return 'mailto:' + business.email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(message)
}
export const services = [
  { n: '01', title: 'Livestock & breeding stock', desc: 'Quality livestock genetics: pigs, indigenous poultry, dairy goats and rabbits.', icon: '🐐', path: '/livestock' },
  { n: '02', title: 'Horticulture', desc: 'High-value fruit trees, seedlings and African leafy vegetables.', icon: '🌱', path: '/horticulture' },
  { n: '03', title: 'Agricultural inputs', desc: 'Seeds, fertilizers and animal feeds for your farm enterprise.', icon: '🌾', path: '/animal-feeds' },
  { n: '04', title: 'Extension & farmer education', desc: 'Personalized technical guidance, community education and farm visits.', icon: '📚', path: '/extension' },
  { n: '05', title: 'Veterinary support', desc: 'Support for farmers facing livestock health and husbandry challenges.', icon: '🩺', path: '/veterinary-support' },
  { n: '06', title: 'Farm planning & management', desc: 'Consultations and practical support for starting and managing an agribusiness.', icon: '📋', path: '/farm-management' }
]
export const farmUnits = [
  { slug: 'piggery', name: 'Piggery unit', type: 'Livestock', icon: '🐖', description: 'Pig breeding and production with an emphasis on quality genetics.', topics: ['Breeding stock enquiries', 'Piggery management', 'Housing and feeding support'] },
  { slug: 'indigenous-poultry', name: 'Indigenous poultry unit', type: 'Livestock', icon: '🐔', description: 'Indigenous birds for farmers interested in poultry enterprises.', topics: ['Indigenous bird enquiries', 'Poultry husbandry', 'Feeding and farm planning'] },
  { slug: 'dairy-goats', name: 'Dairy goat unit', type: 'Livestock', icon: '🐐', description: 'Dairy goats and guidance for farmers developing goat enterprises.', topics: ['Dairy goat enquiries', 'Husbandry and feeding', 'Enterprise planning'] },
  { slug: 'rabbits', name: 'Rabbit unit', type: 'Livestock', icon: '🐇', description: 'Rabbit production and support for aspiring and existing rabbit farmers.', topics: ['Rabbit enquiries', 'Rabbit husbandry', 'Enterprise planning'] },
  { slug: 'horticulture', name: 'Horticulture unit', type: 'Horticulture', icon: '🌿', description: 'High-value fruit trees, seedlings and African leafy vegetables.', topics: ['Fruit-tree and seedling enquiries', 'African leafy vegetables', 'Crop planning support'] }
]
export const products = [
  { id: 1, name: 'Animal feeds', category: 'Farm inputs', icon: '🌾', pack: 'Types and packaging on request', price: 'Request price' },
  { id: 2, name: 'Seeds', category: 'Farm inputs', icon: '🌱', pack: 'Varieties on request', price: 'Request price' },
  { id: 3, name: 'Fruit trees & seedlings', category: 'Horticulture', icon: '🌳', pack: 'Varieties and availability on request', price: 'Request price' },
  { id: 4, name: 'Pigs', category: 'Livestock', icon: '🐖', pack: 'Breed, age and availability on request', price: 'Request price' },
  { id: 5, name: 'Indigenous poultry', category: 'Livestock', icon: '🐔', pack: 'Age and availability on request', price: 'Request price' },
  { id: 6, name: 'Dairy goats', category: 'Livestock', icon: '🐐', pack: 'Breed and availability on request', price: 'Request price' },
  { id: 7, name: 'Rabbits', category: 'Livestock', icon: '🐇', pack: 'Breed and availability on request', price: 'Request price' },
  { id: 8, name: 'African leafy vegetables', category: 'Horticulture', icon: '🥬', pack: 'Varieties and availability on request', price: 'Request price' },
  { id: 9, name: 'Fertilizers', category: 'Farm inputs', icon: '🌿', pack: 'Types and packaging on request', price: 'Request price' }
]
export const articles = [
  { tag: 'LIVESTOCK', title: 'Feeding dairy cattle through a smallholder lens', date: 'Vihiga farm notes' },
  { tag: 'HORTICULTURE', title: 'Planning crops for Vihiga smallholder farms', date: 'Vihiga farm notes' },
  { tag: 'AGRIBUSINESS', title: 'Making small farm plots work harder', date: 'Vihiga farm notes' }
]
