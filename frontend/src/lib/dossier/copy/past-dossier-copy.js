import { formatDate } from '../../format-date.js'
import { reviewLabel } from '../review-label.js'

function formatSubmittedAt(value) {
  return formatDate(value, { empty: 'Submitted date unavailable' })
}

function pastDossierSummary(item) {
  return `${reviewLabel(item.reviewType, item.targetRank)} · Submitted ${formatSubmittedAt(item.submittedAt)}`
}

export { formatSubmittedAt, pastDossierSummary, reviewLabel }
