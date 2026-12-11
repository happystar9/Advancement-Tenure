import FetDetailCard from '../fet-detail-card.jsx'
import ComprehensiveReviewHeader from './comprehensive-review-header.jsx'
import ComprehensiveLandingStatus from './comprehensive-landing-status.jsx'
import { SubmitConfirmDialog } from './comprehensive-follow-up.jsx'
import useComprehensiveLanding from '../../../hooks/fet-forms/forms/use-comprehensive-landing.js'

function ComprehensiveLanding({
  facultyName,
  showTitle = true,
  renderHeader,
  canWrite,
  canSubmit,
  canWriteAdditional,
  record,
  additionalReviews = [],
  acknowledgments = [],
  roster = [],
  allMembersAcknowledged,
  isPacketClosed,
  isLoading,
  error,
  dueDate,
  isDueOverdue = false,
  emptyCopy,
  viewer,
  onSaveAcknowledgment,
  onSubmitReview,
  onReopenReview,
  onStartOnline,
  onUpload,
  onViewReview,
  onViewFile,
  onStartAdditionalOnline,
  onStartAdditionalUpload,
  onViewAdditional,
  onDeleteAdditional,
  onUploadNew,
  onCreateNewOnline,
  onDeleteFile,
  onSwitchToOnline,
  isWorking = false,
}) {
  const {
    confirmation, actionBusy, actionError, submitted, isFileRecord, rows, decidedRows, busy,
    editable, canEditOnlineDraft, canDeleteFile, actionLabel, act, startOnline, ask,
    confirm, unlockReview, closeConfirmation, onCreateOnline,
  } = useComprehensiveLanding({
    record, canWrite, canSubmit, acknowledgments, roster, isPacketClosed, isLoading,
    isWorking, onDeleteFile, onSwitchToOnline, onStartOnline, onUploadNew,
    onReopenReview, onSubmitReview, onCreateNewOnline,
  })

  return (
    <div className="grid gap-4">
      <FetDetailCard>
        <div className="px-4 py-4">
          <ComprehensiveReviewHeader
            facultyName={facultyName}
            dueDate={dueDate}
            isDueOverdue={isDueOverdue}
            showTitle={showTitle}
            renderHeader={renderHeader}
            canWrite={editable}
            canSubmit={canSubmit && !isPacketClosed}
            hasRecord={Boolean(record)}
            isSubmitted={submitted}
            isFileRecord={isFileRecord}
            isWorking={busy}
            onStartOnline={onStartOnline || onSwitchToOnline ? startOnline : undefined}
            onUpload={onUpload}
            onSubmitReview={onSubmitReview ? ask('submit') : undefined}
          />
          <ComprehensiveLandingStatus
            error={error || actionError}
            isLoading={isLoading}
            record={record}
            busy={busy}
            actionLabel={actionLabel}
            canEditOnlineDraft={canEditOnlineDraft}
            emptyCopy={emptyCopy}
            submitted={submitted}
            isPacketClosed={isPacketClosed}
            canWriteAdditional={canWriteAdditional}
            additionalReviews={additionalReviews}
            rows={rows}
            allMembersAcknowledged={allMembersAcknowledged}
            viewer={viewer}
            onViewFile={onViewFile}
            onStartOnline={onStartOnline}
            onViewReview={onViewReview}
            onSaveAcknowledgment={onSaveAcknowledgment}
            onStartAdditionalOnline={onStartAdditionalOnline}
            onStartAdditionalUpload={onStartAdditionalUpload}
            onViewAdditional={onViewAdditional}
            onDeleteAdditional={onDeleteAdditional}
            onAskDelete={canDeleteFile ? ask('delete-file') : undefined}
            onUploadNew={canSubmit && !isPacketClosed && onUploadNew ? ask('upload-new') : undefined}
            onReopenReview={canSubmit && !isPacketClosed && onReopenReview ? unlockReview : undefined}
            onAct={act}
          />
        </div>
      </FetDetailCard>
      {confirmation ? (
        <SubmitConfirmDialog
          confirmation={confirmation}
          actionBusy={actionBusy}
          actionError={actionError}
          decidedRows={decidedRows}
          onClose={closeConfirmation}
          onConfirm={confirm}
          onCreateOnline={onCreateOnline}
        />
      ) : null}
    </div>
  )
}

export default ComprehensiveLanding
