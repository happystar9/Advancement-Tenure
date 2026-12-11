import LandingBackButton from '../../landing/landing-back-button.jsx'
import CandidateReviewHeader from '../faculty-review/candidate-review-header.jsx'
import ObservationUploadModal from './observation-upload-modal.jsx'
import { ObservationListCard, ObservationOnlineForm } from './course-observations-views.jsx'
import { REVIEW_STEPS_LABEL } from '../../../lib/fet-forms/prepare-return.js'
import useCourseObservationsWorkspace from '../../../hooks/fet-forms/observation/use-course-observations-workspace.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function observationsBackLabel(isFirstOwnObservation) {
  return isFirstOwnObservation ? 'View all course observations' : 'Back to Course Observations'
}

function UploadPdfButton({ workspace }) {
  return (
    <button
      type="button"
      onClick={workspace.startUploadFromForm}
      disabled={workspace.isWorking}
      className={SECONDARY_BUTTON}
    >
      Upload PDF
    </button>
  )
}

// Mount after observations load so the initial view reflects this member's history.
function CourseObservationsWorkspace(props) {
  const {
    onBackToReviewSteps, backLabel = REVIEW_STEPS_LABEL, facultyName, reviewType, department,
    division, canWrite,
  } = props
  const workspace = useCourseObservationsWorkspace(props)
  const { isOnline, transitionError } = workspace
  const isUploadVisible = canWrite && workspace.editor.active?.status !== 'submitted'
  const backButtonLabel = workspace.isBackToReviewSteps
    ? backLabel
    : observationsBackLabel(workspace.isFirstOwnObservation)

  return (
    <div className={isOnline ? 'mx-auto grid w-full max-w-5xl gap-8' : 'grid gap-8'}>
      <LandingBackButton
        onClick={isOnline ? workspace.returnToObservations : onBackToReviewSteps}
        label={backButtonLabel}
      />
      <div>
        <CandidateReviewHeader
          page="observation"
          facultyName={facultyName}
          reviewType={reviewType}
          department={department}
          division={division}
          actions={isOnline && isUploadVisible ? <UploadPdfButton workspace={workspace} /> : null}
        />
        {isOnline && transitionError ? (
          <p role="alert" className="mt-3 text-sm text-red-700">{transitionError}</p>
        ) : null}
      </div>
      {isOnline
        ? <ObservationOnlineForm workspace={workspace} {...props} />
        : <ObservationListCard workspace={workspace} {...props} />}
      {workspace.isUploadOpen ? (
        <ObservationUploadModal onClose={workspace.closeUpload} onSubmit={workspace.submitUpload} />
      ) : null}
    </div>
  )
}

export default CourseObservationsWorkspace
