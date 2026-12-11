import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import ComprehensivePreview from '../components/fet-forms/comprehensive/comprehensive-preview.jsx'
import QueryStatus from '../components/query-status.jsx'
import useComprehensiveReview from '../hooks/fet-forms/forms/use-comprehensive-review.js'
import useReviewViewParams from '../hooks/use-review-view-params.js'

function ComprehensiveViewPage() {
  const { viewer, reviewId, facultyName, searchParams, previewDoc } = useReviewViewParams()
  const reviewType = searchParams.get('type') || ''
  const comprehensive = useComprehensiveReview(reviewId, viewer)

  return (
    <QueryStatus
      isLoading={comprehensive.isLoading}
      hasError={comprehensive.hasError}
      loadingMessage="Loading comprehensive review..."
      errorMessage="Could not load this comprehensive review. Please try again."
    >
      <div className={FACULTY_PAGE_CLASS}>
        <ComprehensivePreview
          record={comprehensive.record}
          additionalReviews={comprehensive.additionalReviews ?? []}
          facultyName={facultyName}
          reviewType={reviewType}
          onViewFile={previewDoc}
        />
      </div>
    </QueryStatus>
  )
}

export default ComprehensiveViewPage
