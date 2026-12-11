import { Fragment } from 'react'
import FetDetailCard from '../components/fet-forms/fet-detail-card.jsx'
import LetterResponseCard from '../components/fet-forms/letter/letter-response-card.jsx'
import ComprehensivePreview from '../components/fet-forms/comprehensive/comprehensive-preview.jsx'
import FORM_C_COMPONENTS from '../components/fet-forms/form-c/form-c-components.js'
import StatusPage from '../components/fet-forms/status-page.jsx'
import QueryStatus from '../components/query-status.jsx'
import { findLetterResponse, responseHeading } from '../lib/fet-forms/letter/office-letter-sections.js'
import useLetterResponses from '../hooks/fet-forms/letter/use-letter-responses.js'
import useComprehensiveReview from '../hooks/fet-forms/forms/use-comprehensive-review.js'
import useObservations from '../hooks/fet-forms/observation/use-observations.js'
import useMyLetterReview from '../hooks/fet-forms/letter/use-my-letter-review.js'
import useReviewViewParams from '../hooks/use-review-view-params.js'
import { observationFormType } from '../lib/fet-forms/forms/form-c-payload.js'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import { reviewLabel } from '../lib/dossier/review-label.js'

function submittedObservations(observations) {
  return (observations ?? []).filter((item) => item.status === 'submitted')
}

function submittedComprehensive(record) {
  return record?.status === 'submitted' ? record : null
}

function closePreview() {
  window.close()
}

function materialTitle(material, people) {
  if (material === 'observation') {
    return 'Course Observations'
  }

  if (material === 'comprehensive') {
    return 'Comprehensive Review'
  }

  return responseHeading(material, people?.[material])
}

function observationContent({ observation, facultyName, previewDoc }) {
  if (!observation) {
    return (
      <FetDetailCard>
        <p className="px-4 py-4 text-sm text-gray-500">No course observation is on file.</p>
      </FetDetailCard>
    )
  }

  if (observation.source === 'file' && observation.docId) {
    previewDoc(observation.docId)

    return <StatusPage message="Opening course observation preview..." />
  }

  const FormC = FORM_C_COMPONENTS[observationFormType(observation)]

  return (
    <FormC
      facultyName={facultyName || 'this faculty member'}
      reviewerName={observation.observerName || ''}
      payload={observation.payload}
      isReadOnly
      hideBack
      onBack={closePreview}
    />
  )
}

function comprehensiveContent({ assigned, comprehensive, facultyName, previewDoc }) {
  const additionalReviews = (comprehensive.additionalReviews ?? []).filter(
    (row) => row.status === 'submitted',
  )

  return (
    <ComprehensivePreview
      record={submittedComprehensive(comprehensive.record)}
      additionalReviews={additionalReviews}
      facultyName={facultyName}
      reviewType={reviewLabel(assigned.reviewType, assigned.targetRank)}
      onViewFile={previewDoc}
      onBack={closePreview}
    />
  )
}

function responseContent({ material, responses, previewDoc }) {
  return (
    <QueryStatus
      wrapper={Fragment}
      isLoading={responses.isLoading}
      hasError={responses.hasError}
      loadingMessage="Loading response..."
      errorMessage="Could not load this response."
    >
      <LetterResponseCard
        role={material}
        item={findLetterResponse(responses.responses, material)}
        personName={responses.people?.[material] || ''}
        onViewFile={previewDoc}
      />
    </QueryStatus>
  )
}

function materialContent(props) {
  if (props.material === 'observation') {
    return observationContent(props)
  }

  if (props.material === 'comprehensive') {
    return comprehensiveContent(props)
  }

  return responseContent(props)
}

function materialPreview(props) {
  const { material, observations, comprehensive } = props

  if (material === 'observation' && observations.isLoading) {
    return <StatusPage message="Loading course observation..." />
  }

  if (material === 'comprehensive' && comprehensive.isLoading) {
    return <StatusPage message="Loading comprehensive review..." />
  }

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <div>
        <h1 className="whitespace-pre-line text-2xl font-semibold text-badger-800">{materialTitle(material, props.responses.people)}</h1>
        <p className="mt-1 text-sm text-gray-500">Preview shared materials for this review.</p>
      </div>
      {materialContent(props)}
    </div>
  )
}

function FacultyMaterialPreviewPage({ material, itemId, facultyName = '' }) {
  const { viewer, previewDoc } = useReviewViewParams()
  const assigned = useMyLetterReview(viewer)
  const reviewId = assigned.reviewId
  const observations = useObservations(reviewId, viewer)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const responses = useLetterResponses(reviewId, viewer)
  const observation = submittedObservations(observations.observations)
    .find((item) => String(item.id) === String(itemId))

  return (
    <QueryStatus
      isLoading={assigned.isLoading}
      hasError={assigned.hasError || !assigned.hasReview}
      loadingMessage="Loading review materials..."
      errorMessage="Could not load review materials."
    >
      {() => materialPreview({
        material,
        facultyName,
        assigned,
        observations,
        observation,
        comprehensive,
        responses,
        previewDoc,
      })}
    </QueryStatus>
  )
}

export default FacultyMaterialPreviewPage
