import { todayIso, toIsoDate } from '../../format-date.js'

const FORM_D_SECTIONS = [
  { id: 'teaching', count: 5 },
  { id: 'professional-development', count: 3 },
  { id: 'service', count: 4 },
]

function asString(value) {
  return typeof value === 'string' ? value : ''
}

function emptyFormDCriterion() {
  return { evidence: '', comments: '', impression: '' }
}

function emptyFormDPayload(options = {}) {
  return {
    header: {
      facultyName: asString(options.facultyName),
      date: options.isSubmitted ? toIsoDate(options.submittedAt || '') : todayIso(),
      undergoing: asString(options.undergoing),
      reviewerName: asString(options.reviewerName),
    },
    criteria: {
      teaching: Array.from({ length: 5 }, emptyFormDCriterion),
      'professional-development': Array.from({ length: 3 }, emptyFormDCriterion),
      service: Array.from({ length: 4 }, emptyFormDCriterion),
    },
    actionPlan: null,
  }
}

function normalizeFormDPayload(payload, options = {}) {
  const empty = emptyFormDPayload(options)

  if (!payload || typeof payload !== 'object') {
    return empty
  }

  const header = payload.header && typeof payload.header === 'object' ? payload.header : {}
  const criteria = {}

  for (const section of FORM_D_SECTIONS) {
    const list = payload.criteria?.[section.id]

    criteria[section.id] = empty.criteria[section.id].map((item, index) => ({
      ...item,
      evidence: asString(list?.[index]?.evidence),
      comments: asString(list?.[index]?.comments),
      impression: asString(list?.[index]?.impression),
    }))
  }

  return {
    header: {
      facultyName: empty.header.facultyName || asString(header.facultyName),
      date: empty.header.date || asString(header.date),
      undergoing: empty.header.undergoing || asString(header.undergoing),
      reviewerName: asString(header.reviewerName) || empty.header.reviewerName,
    },
    criteria,
    actionPlan: payload.actionPlan == null ? null : asString(payload.actionPlan),
  }
}

function isBlank(value) {
  return !asString(value).trim()
}

function formDSubmitError(payload) {
  const errors = []
  let hasMissingRatings = false
  let hasMissingEvidence = false

  for (const section of FORM_D_SECTIONS) {
    for (const item of payload.criteria[section.id]) {
      if (item.impression === '') {
        hasMissingRatings = true
      }

      if (isBlank(item.evidence)) {
        hasMissingEvidence = true
      }
    }
  }

  if (hasMissingRatings) {
    errors.push(
      'All ratings (Exceeds Expectations, Meets Expectations, Does Not Meet Expectations) are required to submit',
    )
  }

  if (hasMissingEvidence) {
    errors.push('Evidence is required for every criterion to submit')
  }

  return errors.length > 0 ? errors.join('\n') : null
}

export { emptyFormDPayload, FORM_D_SECTIONS, formDSubmitError, normalizeFormDPayload }
