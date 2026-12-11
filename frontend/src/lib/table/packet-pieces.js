import { findLetterResponse } from '../fet-forms/letter/office-letter-sections.js'

const RESPONSE_OFFICES = [
  { id: 'candidate', label: 'Candidate' },
  { id: 'chair', label: 'Chair' },
  { id: 'dean', label: 'Dean' },
]

function observationDetail(item) {
  return [item.courseObserved, item.observedOn, item.status].filter(Boolean).join(' - ')
}

function observationViewPath(reviewId, observationId) {
  const params = new URLSearchParams({ review: String(reviewId), observation: String(observationId) })

  return `/observation-view?${params}`
}

function observationMenuItems(observations, reviewId) {
  return (observations ?? []).flatMap((item) => {
    const label = item.observerName || 'Course observation'
    const detail = observationDetail(item)
    const evidence = (item.evidence ?? []).map((file) => ({
      key: `evidence-${file.id}`,
      label: `${label}: ${file.name || 'Evidence file'}`,
      detail,
      docId: file.docId,
    }))

    const main = item.docId
      ? { key: `observation-${item.id}`, label, detail, docId: item.docId }
      : { key: `observation-${item.id}`, label, detail, viewPath: observationViewPath(reviewId, item.id) }

    return [main, ...evidence]
  })
}

// A lone uploaded file opens straight in SharePoint; forms and group reviews open the read-only page.
function comprehensiveDocId(comprehensive) {
  const hasAdditional = (comprehensive?.additionalReviews ?? []).length > 0

  return hasAdditional ? null : comprehensive?.record?.docId || null
}

function comprehensiveViewPath(reviewId, row) {
  const params = new URLSearchParams({ review: String(reviewId), faculty: row.name || '', type: row.reviewType || '' })

  return `/comprehensive-view?${params}`
}

function letterViewPath(reviewId, row) {
  const params = new URLSearchParams({ review: String(reviewId), faculty: row.name || '' })

  return `/letter-view?${params}`
}

function hasResponseFiles(responses) {
  return (responses ?? []).some((item) => (item?.attachments ?? []).length > 0)
}

function submittedOfficeCount(responses) {
  return RESPONSE_OFFICES.filter((office) => findLetterResponse(responses, office.id)?.isSubmitted).length
}

function responsesStatus(responses) {
  const count = submittedOfficeCount(responses)

  if (count === RESPONSE_OFFICES.length) {
    return 'All responses received'
  }

  return `${count} of ${RESPONSE_OFFICES.length} received`
}

function hasAllResponses(responses) {
  return submittedOfficeCount(responses) === RESPONSE_OFFICES.length
}

// observationChecks is the backend's list of team members and whether each has submitted an observation.
function observationGap(observationChecks) {
  const members = observationChecks ?? []
  const doneCount = members.filter((member) => member.isChecked).length

  if (members.length === 0 || doneCount >= members.length) {
    return null
  }

  return `Received ${doneCount} of ${members.length} observations`
}

function letterGap(row, hasLetterFile) {
  if (!hasLetterFile) {
    return 'Missing Letter of Recommendation'
  }

  return row.isLetterComplete ? null : 'Missing FET member signatures on Letter of Recommendation'
}

function responseGaps(responses) {
  return RESPONSE_OFFICES
    .filter((office) => !findLetterResponse(responses, office.id)?.isSubmitted)
    .map((office) => `Missing ${office.label} response to Letter`)
}

function missingPacketPieces({ row, observationChecks, comprehensive, hasLetterFile, responses }) {
  const comprehensiveGap = comprehensive?.record?.status === 'submitted' ? null : 'Missing comprehensive review'

  return [
    observationGap(observationChecks),
    comprehensiveGap,
    letterGap(row, hasLetterFile),
    ...responseGaps(responses),
  ].filter(Boolean)
}

export {
  comprehensiveDocId,
  comprehensiveViewPath,
  hasAllResponses,
  hasResponseFiles,
  letterViewPath,
  missingPacketPieces,
  observationMenuItems,
  responsesStatus,
}
