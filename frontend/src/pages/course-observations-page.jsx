import { useNavigate, useSearchParams } from 'react-router-dom'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import CourseObservationsWorkspace from '../components/fet-forms/observations/course-observations-workspace.jsx'
import AssignedTeamGate from '../components/fet-forms/workflow/assigned-team-gate.jsx'
import prepareReturn from '../lib/fet-forms/prepare-return.js'
import useAssignedTeam from '../hooks/fet-forms/page/use-assigned-team.js'
import useObservations from '../hooks/fet-forms/observation/use-observations.js'
import useDocActions from '../hooks/docs/use-doc-actions.js'
import useSharedSamples from '../hooks/samples/use-shared-samples.js'
import useCoursesTaught from '../hooks/dossier/use-courses-taught.js'
import { observedCourseOptions } from '../lib/fet-forms/observation/observed-course-options.js'
import { homePath } from '../lib/login/role-path.js'
import { displayReviewType } from '../lib/dossier/review-label.js'
import teamFormDue from '../lib/fet-forms/team-form-due.js'

function CourseObservationsPage() {
  const setup = useAssignedTeam()
  const { assigned, team, viewer, reviewId } = setup
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const observations = useObservations(reviewId, viewer)
  const { previewDoc } = useDocActions()
  const { openReviewSample } = useSharedSamples()
  const { courses } = useCoursesTaught(team?.facultyId)
  const back = prepareReturn(searchParams)

  function goToReviewSteps() {
    navigate(homePath(back.params))
  }

  return (
    <AssignedTeamGate
      setup={setup}
      isLoading={observations.isLoading}
      hasError={observations.hasError}
      signInMessage="Sign in as an evaluation team member to load course observations."
      loadingMessage="Loading course observations..."
      errorMessage="Could not load course observations. Please try again."
    >
      {() => (
        <div className={FACULTY_PAGE_CLASS}>
          <CourseObservationsWorkspace
            key={`${reviewId}-${viewer.facultyId}-${viewer.roleName}`}
            onBackToReviewSteps={goToReviewSteps}
            backLabel={back.label}
            facultyName={team.faculty || 'Assigned review'}
            reviewType={displayReviewType(team)}
            department={team.department}
            division={team.division}
            reviewerName={assigned.viewer?.name || ''}
            viewerFacultyId={viewer.facultyId}
            canWrite={observations.canWrite}
            roster={team.roster ?? []}
            courseOptions={observedCourseOptions(courses)}
            observations={observations.observations}
            dueDate={teamFormDue(team).date}
            isDueOverdue={teamFormDue(team).isOverdue}
            onCreateDraft={observations.createDraft}
            onSave={observations.saveDraft}
            onSubmit={observations.submit}
            onSubmitFile={observations.submitFile}
            onDiscard={observations.discardDraft}
            onAddEvidence={observations.addEvidence}
            onRemoveEvidence={observations.removeEvidence}
            onViewFile={previewDoc}
            onOpenSample={(sampleId) => openReviewSample(reviewId, sampleId)}
          />
        </div>
      )}
    </AssignedTeamGate>
  )
}

export default CourseObservationsPage
