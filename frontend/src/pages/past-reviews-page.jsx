import DossierPastReviews from '../components/dossier/past-reviews/dossier-past-reviews.jsx'
import PastReviewDetail from '../components/dossier/past-reviews/past-review-detail.jsx'
import PastReviewPacket from '../components/dossier/past-reviews/past-review-packet.jsx'
import { pastDossierForReview } from '../lib/dossier/past-reviews/past-review-outcome.js'
import QueryStatus from '../components/query-status.jsx'
import { FacultyDrillIn } from '../components/landing/faculty-overview-back.jsx'
import useDossier from '../hooks/dossier/use-dossier.js'
import usePastDossier from '../hooks/dossier/use-past-dossier.js'
import usePastDossiers from '../hooks/dossier/use-past-dossiers.js'
import useSwitchRole from '../hooks/login/use-switch-role.js'
import useViewer from '../hooks/login/use-viewer.js'

function selectedReview(reviews, reviewId) {
  return (reviews ?? []).find((review) => String(review.id) === String(reviewId)) ?? null
}

function PastReviewsPage({ facultyId, isDetail = false }) {
  const viewer = useViewer()
  const switchRole = useSwitchRole()
  const roleName = viewer.roleName || 'faculty_member'
  const { reviews, facultyName, isLoading, hasError } = useDossier(facultyId)
  const past = usePastDossiers(facultyId)
  const review = isDetail ? selectedReview(reviews, viewer.reviewId) : null
  const reviewDossier = usePastDossier(facultyId, review?.dossierId ?? null)
  const isLoadingFiles = Boolean(review?.dossierId) && !reviewDossier.dossier && !reviewDossier.hasError

  function openReview(target) {
    switchRole(roleName, '/home?view=past-review', { reviewId: String(target.id) }).catch(() => {})
  }

  function backToList() {
    switchRole(roleName, '/home?view=past-reviews', { reviewId: null }).catch(() => {})
  }

  function loadedView() {
    if (isDetail && review && review.type !== 'annual') {
      return (
        <PastReviewPacket
          review={review}
          pastDossier={pastDossierForReview(review, past.pastDossiers)}
          dossier={reviewDossier.dossier}
          isLoadingDossier={isLoadingFiles}
          facultyId={facultyId}
          facultyName={facultyName || ''}
          onBack={backToList}
        />
      )
    }

    if (isDetail) {
      return (
        <PastReviewDetail
          reviewId={viewer.reviewId}
          reviews={reviews}
          categories={reviewDossier.dossier?.categories ?? []}
          isLoadingFiles={isLoadingFiles}
          onBack={backToList}
          onOpenReview={openReview}
        />
      )
    }

    return <DossierPastReviews reviews={reviews} pastDossiers={past.pastDossiers} onOpenReview={openReview} />
  }

  if (!facultyId) {
    return (
      <FacultyDrillIn>
        <h1 className="text-lg font-semibold text-badger-800">Past reviews</h1>
      </FacultyDrillIn>
    )
  }

  return (
    <QueryStatus
      wrapper={FacultyDrillIn}
      isLoading={isLoading || past.isLoading}
      hasError={hasError || past.hasError}
      loadingMessage="Loading past reviews..."
      errorMessage="Could not load past reviews."
    >
      {loadedView}
    </QueryStatus>
  )
}

export default PastReviewsPage
