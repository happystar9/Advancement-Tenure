import FetDetailCard from '../fet-forms/fet-detail-card.jsx'
import FetFacultyInfo from '../fet-forms/faculty-review/fet-faculty-info.jsx'
import PrepareStepPage from '../fet-forms/workflow/prepare-step-page.jsx'
import ComprehensivePreview from '../fet-forms/comprehensive/comprehensive-preview.jsx'
import ObservationPanel from '../fet-forms/observations/observation-panel.jsx'
import PacketOfficeResponses from '../fet-forms/faculty-review/packet-office-responses.jsx'
import LetterPanel from '../fet-forms/letter/letter-panel.jsx'
import QueryStatus from '../query-status.jsx'
import { displayReviewType } from '../../lib/dossier/review-label.js'
import useDocActions from '../../hooks/docs/use-doc-actions.js'
import useComprehensiveReview from '../../hooks/fet-forms/forms/use-comprehensive-review.js'
import useLetterResponses from '../../hooks/fet-forms/letter/use-letter-responses.js'
import useObservations from '../../hooks/fet-forms/observation/use-observations.js'
import teamFormDue from '../../lib/fet-forms/team-form-due.js'

const PREPARE_STEPS = new Set(['faculty', 'prepare-comprehensive'])
const DOSSIER_STEP = 'dossier'

function StepHeading({ team }) {
  return (
    <div className="px-1">
      <h1 className="text-2xl font-bold text-badger-800">{team.faculty || 'FET review'}</h1>
      <p className="mt-1 text-sm text-gray-600">
        {[displayReviewType(team), team.department, team.division].filter(Boolean).join(' · ')}
      </p>
      <p className="mt-2 text-xs text-gray-500">View only. The FET's actions are hidden for admins.</p>
    </div>
  )
}

function AdminObservations({ team, viewer, previewDoc }) {
  const observations = useObservations(String(team.reviewId), viewer)

  return (
    <ObservationPanel
      facultyName={team.faculty || ''}
      reviewerName=""
      viewerFacultyId={viewer.facultyId}
      canWrite={false}
      roster={team.roster ?? []}
      observations={observations.observations ?? []}
      isLoading={observations.isLoading}
      dueDate={teamFormDue(team).date}
      isDueOverdue={teamFormDue(team).isOverdue}
      onViewFile={previewDoc}
    />
  )
}

function AdminComprehensive({ team, viewer, previewDoc }) {
  const comprehensive = useComprehensiveReview(String(team.reviewId), viewer)

  return (
    <QueryStatus
      isLoading={comprehensive.isLoading}
      hasError={comprehensive.hasError}
      loadingMessage="Loading comprehensive review..."
      errorMessage="Could not load this comprehensive review. Please try again."
    >
      <ComprehensivePreview
        record={comprehensive.record}
        additionalReviews={comprehensive.additionalReviews ?? []}
        facultyName={team.faculty || ''}
        reviewType={team.reviewType || ''}
        onViewFile={previewDoc}
      />
    </QueryStatus>
  )
}

function AdminResponses({ team, viewer, previewDoc }) {
  const responses = useLetterResponses(String(team.reviewId), viewer)

  return (
    <FetDetailCard>
      <div className="grid gap-3 px-4 py-4">
        <h2 className="text-lg font-semibold text-badger-800">Responses to Letter of Recommendation</h2>
        {responses.isLoading ? <p role="status" className="text-sm text-gray-500">Loading responses...</p> : null}
        {responses.hasError ? <p role="alert" className="text-sm text-red-700">Could not load the responses.</p> : null}
        {responses.isLoading || responses.hasError ? null : (
          <PacketOfficeResponses responses={responses.responses} people={responses.people} onViewFile={previewDoc} />
        )}
      </div>
    </FetDetailCard>
  )
}

function stepContent(stepId, { team, viewer, previewDoc, onOpenStep }) {
  if (PREPARE_STEPS.has(stepId)) {
    return (
      <PrepareStepPage activeTile={stepId} team={team} onViewDossier={() => onOpenStep(DOSSIER_STEP, stepId)}
        onViewObservations={() => onOpenStep('observation', stepId)}
        onOpenNextStep={(nextStepId) => onOpenStep(nextStepId, stepId)} />
    )
  }

  if (stepId === DOSSIER_STEP) {
    return <FetFacultyInfo layout="page" facultyId={team.facultyId} team={team} audience="admin" />
  }

  if (stepId === 'observation') {
    return <AdminObservations team={team} viewer={viewer} previewDoc={previewDoc} />
  }

  if (stepId === 'comprehensive') {
    return <AdminComprehensive team={team} viewer={viewer} previewDoc={previewDoc} />
  }

  if (stepId === 'letter') {
    return (
      <LetterPanel isReadOnly reviewId={String(team.reviewId)} viewer={viewer} facultyName={team.faculty || ''}
        onViewFile={previewDoc} showShare={false} />
    )
  }

  if (stepId === 'packet') {
    return <AdminResponses team={team} viewer={viewer} previewDoc={previewDoc} />
  }

  return <p role="status" className="text-sm text-gray-500">This step could not be found.</p>
}

// Admins look into a FET step here without any of the FET's actions.
function AdminStepView({ stepId, team, viewer, onOpenStep }) {
  const { previewDoc } = useDocActions()

  return (
    <div className="grid gap-6">
      <StepHeading team={team} />
      {stepContent(stepId, { team, viewer, previewDoc, onOpenStep })}
    </div>
  )
}

export default AdminStepView
