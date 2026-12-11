import { PAST_REVIEW_GROUP, categoriesForGroup } from '../dossier-walk-groups.js'

function dayOf(value) {
  return String(value || '').slice(0, 10)
}

function byStartDate(left, right) {
  return dayOf(left.dateStarted).localeCompare(dayOf(right.dateStarted))
}

function flattenItems(node) {
  const nested = (node?.folders ?? []).flatMap(flattenItems)

  return [...(node?.items ?? []), ...nested]
}

function nextStartAfter(review, reviews) {
  const later = [...(reviews ?? [])]
    .sort(byStartDate)
    .find(function startsLater(other) {
      return other.dossierId === review.dossierId && dayOf(other.dateStarted) > dayOf(review.dateStarted)
    })

  return later ? dayOf(later.dateStarted) : ''
}

function belongsToReview(item, review, nextStart) {
  if (item.source === 'annual-review') {
    return false
  }

  if (item.reviewStarted) {
    return dayOf(item.reviewStarted) === dayOf(review.dateStarted)
  }

  const createdOn = dayOf(item.createdAt)

  if (!createdOn || createdOn < dayOf(review.dateStarted)) {
    return false
  }

  return !nextStart || createdOn < nextStart
}

function reviewSections(review, reviews, categories) {
  const nextStart = nextStartAfter(review, reviews)

  return categoriesForGroup(PAST_REVIEW_GROUP, categories)
    .map(function sectionFor(category) {
      return {
        id: category.id,
        name: category.name,
        items: flattenItems(category).filter(function isForReview(item) {
          return belongsToReview(item, review, nextStart)
        }),
      }
    })
    .filter(function hasItems(section) {
      return section.items.length > 0
    })
}

function countSectionItems(sections) {
  return sections.reduce(function sumItems(total, section) {
    return total + section.items.length
  }, 0)
}

function pastReviewsNewestFirst(reviews) {
  return (reviews ?? [])
    .filter(function isPast(review) {
      return !review.isCurrent
    })
    .sort(byStartDate)
    .reverse()
}

function isAnnualReview(review) {
  return review?.type === 'annual'
}

function reviewYear(review) {
  return dayOf(review?.dateStarted).slice(0, 4)
}

export { countSectionItems, isAnnualReview, pastReviewsNewestFirst, reviewSections, reviewYear }
