import FormLanding from '../form-landing/form-landing.jsx'
import OnlineForm from '../online-form/online-form.jsx'
import FetComprehensiveWorkspace from './fet-comprehensive-workspace.jsx'
import ComprehensiveUploadDialogs from './comprehensive-upload-dialogs.jsx'
import useComprehensivePanel from '../../../hooks/fet-forms/forms/use-comprehensive-panel.js'
import DueStamp from '../due-stamp.jsx'

function ComprehensiveWorkspace(props) {
  const isFet = Boolean(props.isFet)
  const panel = useComprehensivePanel({
    isFet,
    canWrite: props.canWrite,
    canSubmit: props.canSubmit,
    record: props.record,
    additionalReviews: props.additionalReviews,
    viewer: props.viewer,
    onSave: props.onSave,
    onSubmit: props.onSubmit,
    onReopen: props.onReopen,
    onSubmitFile: props.onSubmitFile,
    onUploadFile: props.onUploadFile,
    onSaveAdditional: props.onSaveAdditional,
    onSubmitAdditional: props.onSubmitAdditional,
    onSubmitAdditionalFile: props.onSubmitAdditionalFile,
    onUploadAdditionalFile: props.onUploadAdditionalFile,
    onDeleteAdditional: props.onDeleteAdditional,
    onDeleteFile: props.onDeleteFile,
  })

  if (isFet) {
    return (
      <>
        <FetComprehensiveWorkspace {...props} panel={panel} />
        <ComprehensiveUploadDialogs isFet record={props.record} panel={panel} />
      </>
    )
  }

  if (['new-online', 'online', 'preview'].includes(panel.entryMode)) {
    return (
      <>
      <OnlineForm
        key={`comprehensive-form-${panel.entryMode}`}
        isNew={panel.entryMode === 'new-online'}
        facultyName={props.facultyName}
        reviewerName={props.reviewerName}
        undergoing={props.undergoing}
        payload={props.record?.payload}
        isSubmitted={props.record?.status === 'submitted'}
        submittedAt={props.record?.submittedAt}
        dueDate={props.dueDate}
        isDueOverdue={props.isDueOverdue}
        isReadOnly={panel.isReadOnly}
        canSubmit={panel.maySubmit}
        isSaving={panel.isWorking}
        error={panel.actionError}
        onBack={panel.back}
        onAutosave={props.canWrite && !panel.isReadOnly ? panel.autosave : undefined}
        onSubmit={panel.maySubmit ? panel.submit : undefined}
        renderToolbar={props.renderNavigation ? ({ flush }) => (
          <>
            {props.renderNavigation({ onBack: async () => { await flush(); panel.back() }, isWorking: panel.isWorking })}
            {props.renderHeader?.({})}
          </>
        ) : undefined}
      />
      </>
    )
  }

  return (
    <>
      {props.renderNavigation?.({})}
      {props.renderHeader?.({})}
      <FormLanding
        kind="review"
        facultyName={props.facultyName}
        canWrite={props.canWrite}
        canSubmit={panel.maySubmit}
        record={props.record}
        isLoading={props.isLoading || panel.isWorking}
        emptyCopy={props.emptyCopy}
        error={panel.actionError}
        dueDate={props.dueDate}
        isDueOverdue={props.isDueOverdue}
        viewer={props.viewer}
        onSubmitReview={panel.maySubmit ? panel.submitDraft : undefined}
        onModeChange={(mode) => panel.openMode(mode)}
        onViewReview={() => panel.openMode('preview')}
        onViewFile={props.onViewFile}
      />
      <ComprehensiveUploadDialogs record={props.record} panel={panel} />
    </>
  )
}

function ComprehensivePanel(props) {
  if (props.hasError) {
    return (
      <p role="alert" className="text-sm text-red-700">
        Could not load the comprehensive review. Refresh the page to try again.
      </p>
    )
  }

  if (props.isLoading) {
    return (
      <div className="grid gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-base font-semibold text-badger-800">Comprehensive Review (Form D)</h2>
          <DueStamp
            value={props.dueDate}
            isDone={props.record?.status === 'submitted'}
            isOverdue={Boolean(props.isDueOverdue)}
          />
        </div>
        <p role="status" className="text-sm text-gray-500">Loading comprehensive review...</p>
      </div>
    )
  }

  // Form D, its agree/disagree, and additional reviews close once the letter is sent, the same as after the packet goes to A&T.
  return <ComprehensiveWorkspace {...props} isPacketClosed={Boolean(props.isPacketClosed || props.isLetterSent)} />
}

export default ComprehensivePanel
