import { useNavigate, useSearchParams } from 'react-router-dom'
import LandingBackButton from '../components/landing/landing-back-button.jsx'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import CandidateReviewHeader from '../components/fet-forms/faculty-review/candidate-review-header.jsx'
import ComprehensivePanel from '../components/fet-forms/comprehensive/comprehensive-panel.jsx'
import AssignedTeamGate from '../components/fet-forms/workflow/assigned-team-gate.jsx'
import useAssignedTeam from '../hooks/fet-forms/page/use-assigned-team.js'
import useComprehensiveReview from '../hooks/fet-forms/forms/use-comprehensive-review.js'
import useDocActions from '../hooks/docs/use-doc-actions.js'
import useSharedSamples from '../hooks/samples/use-shared-samples.js'
import ReviewSamplesButton from '../components/fet-forms/faculty-review/review-samples-button.jsx'
import { COMPREHENSIVE_REVIEW_SAMPLES } from '../lib/fet-forms/review-sample-list.js'
import { homePath } from '../lib/login/role-path.js'
import { displayReviewType } from '../lib/dossier/review-label.js'
import teamFormDue from '../lib/fet-forms/team-form-due.js'
import isTeamPacketClosed from '../lib/fet-forms/shared/packet-closed.js'

function ComprehensiveReviewPage() {
  const setup = useAssignedTeam()
  const { assigned, team, viewer, reviewId } = setup
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const reviewTypeLabel = displayReviewType(team)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const { previewDoc } = useDocActions()
  const { openReviewSample } = useSharedSamples()
  const returnParams = new URLSearchParams(searchParams)
  returnParams.delete('view')

  const { canWrite } = comprehensive

  function goToReviewSteps() {
    navigate(homePath(returnParams))
  }

  return (
    <AssignedTeamGate
      setup={setup}
      isLoading={comprehensive.isLoading}
      hasError={comprehensive.hasError}
      signInMessage="Sign in as an evaluation team member to load the comprehensive review."
      loadingMessage="Loading comprehensive review..."
      errorMessage="Could not load the comprehensive review. Please try again."
    >
      {() => (
        <div className={FACULTY_PAGE_CLASS}>
          <ComprehensivePanel
            key={`${reviewId}-${viewer.facultyId}-${viewer.roleName}`}
            showTitle={false}
            renderNavigation={({ onBack, isWorking } = {}) => (
              <div className="min-h-10">
                <LandingBackButton
                  onClick={onBack || goToReviewSteps}
                  label={onBack ? 'Back to Comprehensive Review Status' : 'Back to review steps'}
                  disabled={isWorking}
                />
              </div>
            )}
            renderHeader={({ actions, dueDate, isDueOverdue, isDone, footerActions }) => (
              <CandidateReviewHeader
                page="comprehensive"
                facultyName={team.faculty}
                reviewType={reviewTypeLabel}
                department={team.department}
                division={team.division}
                actions={(
                  <div className="flex flex-wrap items-center gap-3">
                    <ReviewSamplesButton
                      title="Comprehensive review samples"
                      samples={COMPREHENSIVE_REVIEW_SAMPLES}
                      onOpen={(sampleId) => openReviewSample(reviewId, sampleId)}
                    />
                    {actions}
                  </div>
                )}
                dueDate={dueDate}
                isDueDone={isDone}
                isDueOverdue={isDueOverdue}
                footerActions={footerActions}
              />
            )}
            facultyName={team.faculty || 'Assigned review'}
            reviewerName={assigned.viewer?.name || ''}
            undergoing={reviewTypeLabel}
            canWrite={canWrite}
            isFet={comprehensive.isFet}
            canSubmit={comprehensive.canSubmit}
            canWriteAdditional={comprehensive.canWriteAdditional}
            record={comprehensive.record}
            additionalReviews={comprehensive.additionalReviews ?? []}
            acknowledgments={comprehensive.acknowledgments ?? []}
            allMembersAcknowledged={Boolean(comprehensive.allMembersAcknowledged)}
            isPacketClosed={isTeamPacketClosed(team)}
            isLetterSent={comprehensive.isLetterSent}
            roster={team.roster ?? []}
            emptyCopy={canWrite ? undefined : 'The FET has not created a comprehensive review.'}
            viewer={viewer}
            onSave={comprehensive.saveDraft}
            onSubmit={comprehensive.submit}
            onReopen={comprehensive.reopen}
            onUploadFile={comprehensive.uploadFile}
            onSaveAcknowledgment={comprehensive.saveAcknowledgment}
            onSaveAdditional={comprehensive.saveAdditionalDraft}
            onSubmitAdditional={comprehensive.submitAdditional}
            onSubmitAdditionalFile={comprehensive.submitAdditionalFile}
            onUploadAdditionalFile={comprehensive.uploadAdditionalFile}
            onDeleteAdditional={comprehensive.removeAdditional}
            onDeleteFile={comprehensive.removeFile}
            dueDate={teamFormDue(team).date}
            isDueOverdue={teamFormDue(team).isOverdue}
            onViewFile={previewDoc}
          />
        </div>
      )}
    </AssignedTeamGate>
  )
}

export default ComprehensiveReviewPage
