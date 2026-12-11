import { currentReviewType } from '../dossier/review-label.js'
import { REVIEW_TYPE } from '../review-types.js'

const ACTIVE_LABELS = {
  [REVIEW_TYPE.interim]: 'Interim review',
  [REVIEW_TYPE.advancementInterim]: 'Interim review',
  [REVIEW_TYPE.tenure]: 'Tenure review',
  [REVIEW_TYPE.advancementTenure]: 'Tenure review',
  [REVIEW_TYPE.advancement]: 'Rank advancement',
}

const NO_DUE = { label: '', date: '', isOverdue: false }

function activeReviewDue(dossier) {
  const type = currentReviewType(dossier?.reviews)
  const date = dossier?.walk?.editDue

  if (!type || !date || !ACTIVE_LABELS[type]) {
    return null
  }

  return { label: ACTIVE_LABELS[type], date: String(date).slice(0, 10), isOverdue: Boolean(dossier.walk.isEditOverdue) }
}

// The server sets isOverdue on both the open review's walk and the scheduled due date.
function nextDossierDue(person, dossier) {
  const active = activeReviewDue(dossier)
  const scheduled = person?.scheduledDossierDue

  if (active) {
    return active
  }

  return scheduled ? { ...scheduled, isOverdue: Boolean(scheduled.isOverdue) } : NO_DUE
}

export default nextDossierDue
