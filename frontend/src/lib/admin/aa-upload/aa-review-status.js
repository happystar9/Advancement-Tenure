import { AA_STATUS } from '../../review-status.js'

function needsAaReview(row) {
  const reviewType = String(row.reviewType || '').trim().toLowerCase()

  return Boolean(reviewType) && reviewType !== 'annual'
}

function isAwaitingFet(row) {
  return needsAaReview(row) && (row.aaStatus !== AA_STATUS.approved || row.hasFetTeam === false)
}

export { isAwaitingFet, needsAaReview }
