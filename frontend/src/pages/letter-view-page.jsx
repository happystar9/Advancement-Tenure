import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import LetterPanel from '../components/fet-forms/letter/letter-panel.jsx'
import useReviewViewParams from '../hooks/use-review-view-params.js'

function LetterViewPage() {
  const { viewer, reviewId, facultyName, previewDoc } = useReviewViewParams()

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <LetterPanel
        isReadOnly
        reviewId={reviewId}
        viewer={viewer}
        facultyName={facultyName}
        onViewFile={previewDoc}
        showShare={false}
      />
    </div>
  )
}

export default LetterViewPage
