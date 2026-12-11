import ComprehensiveLanding from './comprehensive-landing.jsx'
import ComprehensiveReviewHeader from './comprehensive-review-header.jsx'
import OnlineForm from '../online-form/online-form.jsx'
import useFormTransition from '../../../hooks/fet-forms/forms/use-form-transition.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function recordFormProps(record) {
  return {
    payload: record?.payload,
    isSubmitted: record?.status === 'submitted',
    submittedAt: record?.submittedAt,
  }
}

function renderComprehensiveToolbar({
  flush,
  uploadAction,
  transition,
  panel,
  renderNavigation,
  isWorking,
  facultyName,
  dueDate,
  isDueOverdue = false,
  showTitle,
  renderPageHeader,
  isOnline,
  editable,
  record,
  transitionError,
} = {}) {
  const onBack = () => transition(flush, () => panel.back())

  return (
    <>
    <div className="flex items-center">
    {renderNavigation ? renderNavigation({ onBack, isWorking }) : (
      <button
        type="button"
        onClick={onBack}
        disabled={isWorking}
        className={`${SECONDARY_BUTTON} w-fit`}
      >
        Back to Comprehensive Review Status
      </button>
    )}
    </div>
    <div className="mb-2 mt-14 w-full">
      <ComprehensiveReviewHeader
        facultyName={facultyName}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        showTitle={showTitle}
        renderHeader={renderPageHeader}
        footerActions={uploadAction}
        isOnline={isOnline}
        canWrite={editable}
        canSubmit={false}
        hasRecord={Boolean(record)}
        isSubmitted={record?.status === 'submitted'}
        isWorking={isWorking}
      />
      {transitionError ? (
        <p role="alert" className="mt-3 text-sm text-red-700">{transitionError}</p>
      ) : null}
    </div>
    </>
  )
}

function FetComprehensiveWorkspace({
  facultyName,
  reviewerName,
  undergoing,
  canWrite,
  canSubmit,
  canWriteAdditional,
  record,
  additionalReviews,
  acknowledgments,
  allMembersAcknowledged,
  isPacketClosed,
  roster,
  isLoading,
  emptyCopy,
  viewer,
  dueDate,
  isDueOverdue = false,
  showTitle = true,
  renderHeader: renderPageHeader,
  renderNavigation,
  onViewFile,
  onSaveAcknowledgment,
  onDeleteAdditional,
  onDeleteFile,
  onReopen,
  panel,
}) {
  const { isTransitioning, transitionError, transition } = useFormTransition()
  const isOnline = ['new-online', 'online', 'preview'].includes(panel.entryMode)
  const isWorking = panel.isWorking || isTransitioning
  const editable = canWrite && record?.status !== 'submitted' && !isPacketClosed
  const sharedFormProps = {
    facultyName,
    reviewerName,
    undergoing,
    error: panel.actionError,
    onBack: panel.back,
  }
  const toolbarProps = {
    transition, panel, renderNavigation, isWorking, facultyName, dueDate, isDueOverdue, showTitle,
    renderPageHeader, isOnline, editable, record, transitionError,
  }

  if (isOnline) {
    return (
      <OnlineForm
        key={`comprehensive-form-${panel.entryMode}`}
        embedded
        {...sharedFormProps}
        {...recordFormProps(record)}
        isNew={panel.entryMode === 'new-online'}
        showReviewerName={false}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        isReadOnly={panel.isReadOnly}
        canSubmit={panel.maySubmit && !isPacketClosed}
        confirmSubmit
        isSaving={isWorking}
        hideBack
        onAutosave={canWrite && !panel.isReadOnly ? panel.autosave : undefined}
        onSubmit={panel.maySubmit && !isPacketClosed ? panel.submit : undefined}
        onUpload={editable && !panel.isReadOnly ? () => panel.openMode('upload') : undefined}
        renderToolbar={(toolbarArgs) => renderComprehensiveToolbar({ ...toolbarProps, ...toolbarArgs })}
      />
    )
  }

  if (panel.entryMode === 'additional-online') {
    return (
      <>
      <OnlineForm
        key="additional-form"
        {...sharedFormProps}
        {...recordFormProps(panel.additionalRecord)}
        isReadOnly={panel.additionalReadOnly}
        canSubmit={!panel.additionalReadOnly}
        isSaving={panel.isWorking}
        onAutosave={!panel.additionalReadOnly ? panel.autosaveAdditional : undefined}
        onSubmit={!panel.additionalReadOnly ? panel.submitAdditionalForm : undefined}
        renderToolbar={renderNavigation ? ({ flush }) => (
          <>
            {renderNavigation({ onBack: () => transition(flush, panel.back), isWorking })}
            {renderPageHeader?.({})}
          </>
        ) : undefined}
      />
      </>
    )
  }

  return (
    <>
    {renderNavigation?.({})}
    <ComprehensiveLanding
      facultyName={facultyName}
      showTitle={showTitle}
      renderHeader={renderPageHeader}
      canWrite={canWrite}
      canSubmit={panel.maySubmit}
      canWriteAdditional={canWriteAdditional}
      record={record}
      additionalReviews={additionalReviews}
      acknowledgments={acknowledgments}
      allMembersAcknowledged={allMembersAcknowledged}
      isPacketClosed={isPacketClosed}
      roster={roster}
      isLoading={isLoading || (panel.isWorking && !panel.uploadMode)}
      emptyCopy={emptyCopy}
      error={panel.actionError}
      dueDate={dueDate}
      isDueOverdue={isDueOverdue}
      viewer={viewer}
      isWorking={isWorking}
      onSaveAcknowledgment={onSaveAcknowledgment}
      onSubmitReview={panel.maySubmit ? panel.submitDraft : undefined}
      onReopenReview={canSubmit && onReopen ? panel.reopen : undefined}
      onUploadNew={canSubmit && onReopen ? panel.uploadNew : undefined}
      onCreateNewOnline={canSubmit && onReopen ? panel.createNewOnline : undefined}
      onDeleteFile={onDeleteFile ? panel.deleteFile : undefined}
      onSwitchToOnline={onDeleteFile ? panel.switchToOnline : undefined}
      onStartOnline={() => panel.openMode('online')}
      onUpload={() => panel.openMode('upload')}
      onViewReview={() => panel.openMode('preview')}
      onStartAdditionalOnline={() => panel.openMode('additional-online', panel.mine)}
      onStartAdditionalUpload={() => panel.openMode('additional-upload')}
      onViewAdditional={(row) => panel.openMode('additional-online', row)}
      onViewFile={onViewFile}
      onDeleteAdditional={onDeleteAdditional ? panel.deleteAdditionalDraft : undefined}
    />
    </>
  )
}

export default FetComprehensiveWorkspace
