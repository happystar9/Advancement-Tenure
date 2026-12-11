import { FacultyDrillIn } from '../components/landing/faculty-overview-back.jsx'
import QueryStatus from '../components/query-status.jsx'
import LetterResponsePanel from '../components/fet-forms/letter/letter-response-panel.jsx'
import useDocActions from '../hooks/docs/use-doc-actions.js'
import useMyLetterReview from '../hooks/fet-forms/letter/use-my-letter-review.js'
import useViewer from '../hooks/login/use-viewer.js'

function FacultyLetterPage({ facultyName = '', initialSection = '', initialObservationId = '' }) {
  const viewer = useViewer()
  const assigned = useMyLetterReview(viewer)
  const { previewDoc } = useDocActions()

  return (
    <QueryStatus
      wrapper={FacultyDrillIn}
      isLoading={assigned.isLoading}
      hasError={assigned.hasError}
      loadingMessage="Loading your review..."
      errorMessage="Could not load your review."
    >
      <FacultyDrillIn>
        {assigned.hasReview ? (
          <LetterResponsePanel
            reviewId={assigned.reviewId}
            viewer={viewer}
            row={null}
            onViewFile={previewDoc}
            facultyName={facultyName}
            reviewType={assigned.reviewType}
            targetRank={assigned.targetRank}
            initialSection={initialSection}
            initialObservationId={initialObservationId}
          />
        ) : (
          <p className="text-sm text-gray-500">No Faculty Evaluation Team letter is available yet.</p>
        )}
      </FacultyDrillIn>
    </QueryStatus>
  )
}

export default FacultyLetterPage
