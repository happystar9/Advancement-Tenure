import { currentReviewType } from '../dossier/review-label.js'

const TOPIC_BY_REVIEW = {
  interim: 'interim-review',
  'advancement_+_interim': 'interim-review',
  tenure: 'tenure-review',
  'advancement_+_tenure': 'tenure-review',
  advancement: 'rank-advancement',
}

const STEP_INDEX = {
  'interim-review': {
    'prepare-dossier': 0,
    'fet-review': 1,
    'respond-lor': 3,
    'admin-review': 4,
  },
  'tenure-review': {
    'prepare-dossier': 0,
    'fet-review': 1,
    'respond-lor': 3,
    'admin-review': 4,
  },
  'rank-advancement': {
    'prepare-dossier': 1,
    'fet-review': 2,
    'respond-lor': 3,
    'admin-review': 4,
  },
}

const ADVANCEMENT_RANKS = new Set(['Instructor', 'Assistant Professor', 'Associate Professor'])

function upcomingTopic(person) {
  if (!person) {
    return ''
  }

  const rank = String(person.rank || '').trim()
  const isTenureTrack = person.tenureStatus === 'On Track'

  if (isTenureTrack) {
    return person.tenureClock?.isInterimAhead ? 'interim-review' : 'tenure-review'
  }

  if (ADVANCEMENT_RANKS.has(rank)) {
    return 'rank-advancement'
  }

  return ''
}

function activePlace(dossier) {
  const topicId = TOPIC_BY_REVIEW[currentReviewType(dossier?.reviews)] || ''
  const current = (dossier?.reviewSteps ?? []).find((step) => step.isCurrent)
  const stepIndex = STEP_INDEX[topicId]?.[current?.id]

  if (!topicId || stepIndex === undefined) {
    return null
  }

  return { topicId, stepIndex }
}

function learnCurrentPlace(dossier, person) {
  return activePlace(dossier) || { topicId: upcomingTopic(person), stepIndex: -1 }
}

export default learnCurrentPlace
