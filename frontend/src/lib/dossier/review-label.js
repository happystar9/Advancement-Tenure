import { ADVANCEMENT_KEYS, REVIEW_LABELS, reviewTypeKey } from '../review-types.js'

const NEXT_RANK = {
  Instructor: 'Assistant Professor',
  'Assistant Professor': 'Associate Professor',
  'Associate Professor': 'Professor',
}

function rankLabel(rank) {
  return String(rank || '').trim()
}

function targetRankFor(currentRank) {
  return NEXT_RANK[String(currentRank || '').trim()] || ''
}

function reviewLabel(type, targetRank) {
  const key = reviewTypeKey(type)
  const base = REVIEW_LABELS[key] || type || 'Review'
  const rankText = rankLabel(targetRank)

  if (!rankText || !ADVANCEMENT_KEYS.has(key)) {
    return base
  }

  if (base.startsWith('Advancement')) {
    return `Advancement to ${rankText}${base.slice('Advancement'.length)}`
  }

  return `${base} to ${rankText}`
}

function displayReviewType(source) {
  if (!source) {
    return ''
  }

  if (source.reviewTypeLabel) {
    return source.reviewTypeLabel
  }

  return reviewLabel(
    source.reviewType || source.type || source.reviewFor,
    source.targetRank,
  )
}

function currentReview(reviews) {
  return (reviews ?? []).find(function isOpen(review) {
    return review.isCurrent
  }) || null
}

function currentReviewType(reviews) {
  return currentReview(reviews)?.type || ''
}

function reviewProgressTitle(type, targetRank) {
  if (!type) {
    return 'Your Review Progress'
  }

  return `Your ${reviewLabel(type, targetRank)} Review Progress`
}

export {
  currentReview,
  currentReviewType,
  displayReviewType,
  rankLabel,
  reviewLabel,
  reviewProgressTitle,
  targetRankFor,
}
