import { useNavigate, useSearchParams } from 'react-router-dom'
import LandingBackButton from '../components/landing/landing-back-button.jsx'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import AssignedTeamGate from '../components/fet-forms/workflow/assigned-team-gate.jsx'
import FetFacultyInfo from '../components/fet-forms/faculty-review/fet-faculty-info.jsx'
import OpenFolderButton from '../components/docs/open-folder-button.jsx'
import prepareReturn from '../lib/fet-forms/prepare-return.js'
import useAssignedTeam from '../hooks/fet-forms/page/use-assigned-team.js'
import { homePath } from '../lib/login/role-path.js'
import { isComprehensivePrepare } from '../lib/dossier/comprehensive-prepare.js'
import { isObservationPrepare } from '../lib/dossier/observation-prepare.js'

function ReviewFacultyPage() {
  const setup = useAssignedTeam()
  const { team, viewer, reviewId } = setup
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const back = prepareReturn(searchParams)
  const overviewPath = homePath(back.params)
  const prepare = searchParams.get('prepare')
  const highlightObservations = isObservationPrepare(prepare)
  const highlightComprehensive = isComprehensivePrepare(prepare)

  function goToReviewSteps() {
    navigate(overviewPath)
  }

  return (
    <AssignedTeamGate
      setup={setup}
      shouldRequireFetRole
      signInMessage="Sign in as an evaluation team member to review faculty information."
      loadingMessage="Loading faculty information..."
      errorMessage="Could not load faculty information. Please try again."
    >
      {() => (
        <div className={FACULTY_PAGE_CLASS}>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <LandingBackButton
              onClick={goToReviewSteps}
              label={back.label}
            />
            <OpenFolderButton reviewId={reviewId} viewer={viewer} kind="dossier" />
          </div>
          <FetFacultyInfo
            key={`${reviewId}-${viewer.facultyId}`}
            layout="page"
            facultyId={team.facultyId}
            team={team}
            highlightObservations={highlightObservations}
            highlightComprehensive={highlightComprehensive}
          />
        </div>
      )}
    </AssignedTeamGate>
  )
}

export default ReviewFacultyPage
