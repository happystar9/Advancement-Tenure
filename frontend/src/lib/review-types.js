const REVIEW_TYPE = {
  annual: 'annual',
  advancement: 'advancement',
  tenure: 'tenure',
  interim: 'interim',
  advancementTenure: 'advancement_+_tenure',
  advancementInterim: 'advancement_+_interim',
}

const REVIEW_TYPE_ALIAS = {
  andTenure: 'advancement_and_tenure',
  andInterim: 'advancement_and_interim',
  bareTenure: 'advancement_tenure',
  bareInterim: 'advancement_interim',
}

const FET_TYPE_LIST = [
  REVIEW_TYPE.advancement,
  REVIEW_TYPE.tenure,
  REVIEW_TYPE.interim,
  REVIEW_TYPE.advancementTenure,
  REVIEW_TYPE.advancementInterim,
]

const FET_REVIEW_TYPES = new Set([
  ...FET_TYPE_LIST,
  REVIEW_TYPE_ALIAS.andTenure,
  REVIEW_TYPE_ALIAS.andInterim,
])

const ADVANCEMENT_TRACKS = [
  REVIEW_TYPE.advancement,
  REVIEW_TYPE.advancementTenure,
  REVIEW_TYPE_ALIAS.andTenure,
  REVIEW_TYPE.advancementInterim,
  REVIEW_TYPE_ALIAS.andInterim,
]

const ADVANCEMENT_KEYS = new Set([
  ...ADVANCEMENT_TRACKS,
  REVIEW_TYPE_ALIAS.bareTenure,
  REVIEW_TYPE_ALIAS.bareInterim,
])

const BOARD_REVIEW_TYPES = new Set([
  REVIEW_TYPE.advancement,
  REVIEW_TYPE.tenure,
  REVIEW_TYPE.advancementTenure,
  REVIEW_TYPE.advancementInterim,
])

const MILESTONE_TYPES = new Set([
  REVIEW_TYPE.tenure,
  REVIEW_TYPE.advancementTenure,
  REVIEW_TYPE.interim,
])

const TENURE_LABEL = 'Advancement + Tenure'
const INTERIM_LABEL = 'Advancement + Interim'

const REVIEW_LABELS = {
  [REVIEW_TYPE.annual]: 'Annual',
  [REVIEW_TYPE.advancement]: 'Advancement',
  [REVIEW_TYPE.tenure]: 'Tenure',
  [REVIEW_TYPE.interim]: 'Interim',
  [REVIEW_TYPE.advancementTenure]: TENURE_LABEL,
  [REVIEW_TYPE.advancementInterim]: INTERIM_LABEL,
  [REVIEW_TYPE_ALIAS.andTenure]: TENURE_LABEL,
  [REVIEW_TYPE_ALIAS.andInterim]: INTERIM_LABEL,
  [REVIEW_TYPE_ALIAS.bareTenure]: TENURE_LABEL,
  [REVIEW_TYPE_ALIAS.bareInterim]: INTERIM_LABEL,
}

function reviewTypeKey(type) {
  return String(type || '')
    .trim()
    .toLowerCase()
    .replace(/&/g, 'and')
    .replace(/[\s-]+/g, '_')
}

export {
  ADVANCEMENT_KEYS,
  ADVANCEMENT_TRACKS,
  BOARD_REVIEW_TYPES,
  FET_REVIEW_TYPES,
  FET_TYPE_LIST,
  MILESTONE_TYPES,
  REVIEW_LABELS,
  REVIEW_TYPE,
  REVIEW_TYPE_ALIAS,
  reviewTypeKey,
}
