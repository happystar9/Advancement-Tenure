import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import FORM_C_COMPONENTS from '../components/fet-forms/form-c/form-c-components.js'
import StatusPage from '../components/fet-forms/status-page.jsx'
import QueryStatus from '../components/query-status.jsx'
import useObservations from '../hooks/fet-forms/observation/use-observations.js'
import useReviewViewParams from '../hooks/use-review-view-params.js'
import { observationFormType } from '../lib/fet-forms/forms/form-c-payload.js'

function observationView(observation, previewDoc) {
  if (!observation || observation.source !== 'form') {
    return <StatusPage message="This course observation could not be found." />
  }

  const FormC = FORM_C_COMPONENTS[observationFormType(observation)]

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <FormC
        facultyName={observation.payload?.facultyName || ''}
        reviewerName={observation.observerName || ''}
        payload={observation.payload}
        isReadOnly
        hideBack
        evidence={observation.evidence ?? []}
        onViewEvidence={previewDoc}
      />
    </div>
  )
}

function ObservationViewPage() {
  const { viewer, reviewId, searchParams, previewDoc } = useReviewViewParams()
  const observationId = searchParams.get('observation') || ''
  const observations = useObservations(reviewId, viewer)
  const observation = (observations.observations ?? []).find((item) => String(item.id) === observationId)

  return (
    <QueryStatus
      isLoading={observations.isLoading}
      hasError={observations.hasError}
      loadingMessage="Loading course observation..."
      errorMessage="Could not load this course observation. Please try again."
    >
      {() => observationView(observation, previewDoc)}
    </QueryStatus>
  )
}

export default ObservationViewPage
