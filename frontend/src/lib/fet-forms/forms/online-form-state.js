import { normalizeFormCPayload } from './form-c-payload.js'
import { normalizeFormDPayload } from './form-d-payload.js'
import { REVIEW_SECTIONS } from '../shared/form-data.js'

function initialPayload(kind, payload, options) {
  if (kind === 'observation') {
    return normalizeFormCPayload(payload, options)
  }

  return normalizeFormDPayload(payload, options)
}

function patchHeader(form, isObservation, field, value) {
  if (isObservation) {
    return { ...form, [field]: value }
  }

  return { ...form, header: { ...form.header, [field]: value } }
}

function patchObservationCriterion(form, index, next) {
  return {
    ...form,
    criteria: form.criteria.map((item, itemIndex) =>
      itemIndex === index
        ? {
            ...item,
            moments: next.evidence ?? item.moments,
            comments: next.comments ?? item.comments,
            rating: next.rating ?? item.rating,
          }
        : item,
    ),
  }
}

function patchReviewCriterion(form, sectionId, index, next) {
  return {
    ...form,
    criteria: {
      ...form.criteria,
      [sectionId]: form.criteria[sectionId].map((item, itemIndex) =>
        itemIndex === index
          ? {
              ...item,
              evidence: next.evidence ?? item.evidence,
              comments: next.comments ?? item.comments,
              impression: next.rating ?? item.impression,
            }
          : item,
      ),
    },
  }
}

function reviewCriterionId(sectionId, index) {
  return `review-criterion-${sectionId}-${index}`
}

function scrollToSection(sectionId) {
  document.getElementById(`review-section-${sectionId}`)?.scrollIntoView({
    behavior: 'smooth',
    block: 'start',
  })
}

function scrollToCriterion(sectionId, index) {
  document.getElementById(reviewCriterionId(sectionId, index))?.scrollIntoView({
    behavior: 'smooth',
    block: 'center',
  })
}

function isBlank(value) {
  return String(value || '').trim() === ''
}

function criterionProgress(item) {
  const hasRating = Boolean(item?.impression)
  const hasEvidence = !isBlank(item?.evidence)

  if (hasRating && hasEvidence) return 'complete'
  if (hasRating || hasEvidence) return 'partial'

  return 'idle'
}

function sectionProgress(items) {
  const list = items || []

  if (list.length === 0 || list.every((item) => criterionProgress(item) === 'idle')) {
    return 'idle'
  }

  if (list.every((item) => criterionProgress(item) === 'complete')) {
    return 'complete'
  }

  return 'partial'
}

function isIncompleteCriterion(item) {
  return criterionProgress(item) !== 'complete'
}

function missingRatingSections(form) {
  return REVIEW_SECTIONS.flatMap((section) => {
    const items = form.criteria?.[section.id] || []
    const missing = items.filter(isIncompleteCriterion).length

    if (missing === 0) {
      return []
    }

    return [{
      id: section.id,
      title: section.title,
      missing,
      total: items.length,
    }]
  })
}

function ratingWarnings(form) {
  const warnings = {}

  for (const section of REVIEW_SECTIONS) {
    warnings[section.id] = (form.criteria?.[section.id] || []).map((item) => ({
      rating: item.impression === '',
      evidence: isBlank(item.evidence),
    }))
  }

  return warnings
}

export {
  criterionProgress,
  initialPayload,
  missingRatingSections,
  patchHeader,
  patchObservationCriterion,
  patchReviewCriterion,
  ratingWarnings,
  reviewCriterionId,
  scrollToCriterion,
  scrollToSection,
  sectionProgress,
}
