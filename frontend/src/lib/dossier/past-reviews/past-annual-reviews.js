import { MILESTONE_TYPES } from '../../review-types.js'

function reviewStartedOn(review) {
  return review?.dateStarted || ''
}

function latestMilestone(reviews) {
  return (reviews ?? []).reduce(function laterMilestone(latest, review) {
    if (review.isCurrent || !MILESTONE_TYPES.has(review.type)) {
      return latest
    }

    if (!latest || reviewStartedOn(review) > reviewStartedOn(latest)) {
      return review
    }

    return latest
  }, null)
}

function isAnnualAfterMilestone(review, cutoff, shouldSkipCurrent) {
  if (shouldSkipCurrent && review.isCurrent) {
    return false
  }

  if (review.type !== 'annual') {
    return false
  }

  if (!cutoff) {
    return true
  }

  return reviewStartedOn(review) > cutoff
}

function annualReviewsSinceLastMilestone(reviews) {
  const cutoff = reviewStartedOn(latestMilestone(reviews))

  return (reviews ?? []).filter(function isPastAnnual(review) {
    return isAnnualAfterMilestone(review, cutoff, true)
  })
}

function annualReviewsForDossier(reviews) {
  const cutoff = reviewStartedOn(latestMilestone(reviews))

  return (reviews ?? []).filter(function isDossierAnnual(review) {
    return isAnnualAfterMilestone(review, cutoff, false)
  })
}

function annualReviewItem(review) {
  const year = String(review?.dateStarted || '').slice(0, 4)

  return {
    id: `annual-review-${review.id}`,
    source: 'annual-review',
    name: year ? `Annual review ${year}` : 'Annual review',
    createdAt: review.dateStarted || '',
    reviewId: review.id,
    isLocked: true,
  }
}

function annualReviewItems(reviews) {
  return annualReviewsForDossier(reviews).map(annualReviewItem)
}

function happenedBeforeSubmit(happenedOn, submittedAt) {
  if (!submittedAt) {
    return true
  }

  return String(happenedOn || '') <= String(submittedAt)
}

function annualReviewsForFet(reviews, submittedAt) {
  const cutoff = reviewStartedOn(latestMilestone(reviews))

  return (reviews ?? []).filter(function isVisibleAnnual(review) {
    if (review.type !== 'annual') {
      return false
    }

    if (review.isCurrent && !happenedBeforeSubmit(review.dateStarted, submittedAt)) {
      return false
    }

    if (!cutoff) {
      return true
    }

    return reviewStartedOn(review) > cutoff
  })
}

const ANNUAL_FILE_LABELS = ['Annual Evaluations', 'Comprehensive Review (Form D)']

function annualFileFolders(categories, submittedAt) {
  return ANNUAL_FILE_LABELS.map(function folderForLabel(label) {
    const category = (categories ?? []).find(function matchName(item) {
      return item.name === label
    })
    const items = (category?.items ?? []).filter(function isAnnualFile(doc) {
      return doc?.reviewType === 'annual' && happenedBeforeSubmit(doc.createdAt, submittedAt)
    })

    if (!category || items.length === 0) {
      return null
    }

    return {
      id: category.id,
      name: category.name,
      items,
      folders: [],
    }
  }).filter(Boolean)
}

export {
  annualFileFolders,
  annualReviewItems,
  annualReviewsForDossier,
  annualReviewsForFet,
  annualReviewsSinceLastMilestone,
}
