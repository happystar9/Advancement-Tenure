import { useSearchParams } from 'react-router-dom'
import FormHeader from './form-header.jsx'
import ImpressionAddendum from './impression-addendum.jsx'
import FormSections from './form-sections.jsx'
import OnlineFormChrome from './online-form-chrome.jsx'
import OnlineFormStatus from './online-form-status.jsx'
import ReviewSectionNav from './review-section-nav.jsx'
import { missingRatingSections, ratingWarnings } from '../../../lib/fet-forms/forms/online-form-state.js'
import useOnlineForm from '../../../hooks/fet-forms/forms/use-online-form.js'
import { SubmitConfirmDialog } from '../comprehensive/comprehensive-follow-up.jsx'
import DueStamp from '../due-stamp.jsx'
import FORM_SHELL_CLASS from '../form-shell-class.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

const MATERIAL_LINK =
  'cursor-pointer font-medium text-badger-700 underline hover:text-orange-700'

function reviewMaterialPath(pathname, searchParams) {
  const next = new URLSearchParams(searchParams)

  next.delete('view')
  next.delete('prepare')

  const query = next.toString()

  return query ? `${pathname}?${query}` : pathname
}

function FormDIntro() {
  const [searchParams] = useSearchParams()
  const dossierHref = reviewMaterialPath('/review-faculty', searchParams)
  const observationsHref = reviewMaterialPath('/course-observations', searchParams)

  return (
    <p className="my-5 text-xs leading-5 text-gray-600">
      Deans, chairs, and Faculty Evaluation Teams (FETs) should use this
      form as part of the official review for A&amp;T applications. Use the{' '}
      <a
        href={dossierHref}
        target="_blank"
        rel="noopener noreferrer"
        className={MATERIAL_LINK}
      >
        dossier
      </a>
      {' '}and{' '}
      <a
        href={observationsHref}
        target="_blank"
        rel="noopener noreferrer"
        className={MATERIAL_LINK}
      >
        course observations
      </a>
      {' '}to help you evaluate the faculty member’s excellence in
      teaching, professional development, and service.
    </p>
  )
}

function OnlineForm({
  facultyName,
  reviewerName,
  showReviewerName = true,
  undergoing,
  payload,
  dueDate,
  isDueOverdue = false,
  isSubmitted = false,
  submittedAt,
  isReadOnly = false,
  canSubmit = true,
  confirmSubmit = false,
  isSaving = false,
  error = "",
  onBack,
  hideBack = false,
  onAutosave,
  onSubmit,
  onUpload,
  embedded = false,
  isNew = false,
  renderToolbar,
}) {
  const {
    form, setForm, notice, isError, saveError, isFinishing, showFieldWarnings,
    isConfirming, confirmationError, isBusy, flush, goBack, saveEdits,
    uploadInstead, submit, submitForm, changeHeader, closeConfirmation,
  } = useOnlineForm({
    facultyName, reviewerName, undergoing, payload, isSubmitted, submittedAt,
    isReadOnly, canSubmit, confirmSubmit, isSaving, onBack, onAutosave, onSubmit, onUpload,
  })
  const showPageToolbar = Boolean(renderToolbar)
  const showSaveEdits = !isReadOnly && (isNew || embedded) && !(confirmSubmit && canSubmit && onSubmit);
  const formClass =
    embedded && !showPageToolbar
      ? "w-full text-badger-800"
      : `relative ${FORM_SHELL_CLASS}`;

  return (
    <div className={showPageToolbar ? "mx-auto w-full max-w-5xl" : undefined}>
      {renderToolbar?.({
        flush,
        uploadAction: onUpload && !isReadOnly ? (
          <button
            type="button"
            disabled={isBusy}
            onClick={uploadInstead}
            className={SECONDARY_BUTTON}
          >
            Upload PDF
          </button>
        ) : null,
      })}
      <form onSubmit={submit} className={formClass}>
        {!showPageToolbar ? (
          <OnlineFormChrome
            facultyName={facultyName}
            undergoing={undergoing}
            isBusy={isBusy}
            onUpload={onUpload ? uploadInstead : undefined}
            hideBack={hideBack}
            onBack={() => goBack()}
          />
        ) : null}
        <div
          className={`sticky top-0 z-20 -mx-4 bg-badger-50/95 px-4 sm:-mx-6 sm:px-6 ${
            showPageToolbar ? "pt-1.5" : "pt-2"
          }`}
        >
          <div className="grid items-center gap-1 border-b border-badger-200 pb-1 sm:grid-cols-[1fr_auto_1fr]">
            <h1 className="text-center text-sm font-semibold sm:col-start-2">
              Comprehensive Review
            </h1>
            <DueStamp value={dueDate} isDone={isSubmitted} isOverdue={isDueOverdue} className="justify-self-end" />
          </div>
          <div className="py-1">
            <ReviewSectionNav form={form} />
          </div>
        </div>
        <FormHeader
          values={form.header}
          isReadOnly={isReadOnly || isFinishing}
          showReviewerName={showReviewerName}
          onChange={changeHeader}
        />
        <FormDIntro />
        <FormSections
          form={form}
          isReadOnly={isReadOnly || isFinishing}
          warnings={showFieldWarnings ? ratingWarnings(form) : null}
          onChange={setForm}
        />
        <div className="mt-5">
          <ImpressionAddendum />
        </div>
        <OnlineFormStatus
          error={error}
          notice={notice}
          isError={isError}
          saveError={saveError}
          isReadOnly={isReadOnly}
          canSubmit={canSubmit}
          onSubmit={onSubmit}
          isBusy={isBusy}
          isFinishing={isFinishing}
          onSaveEdits={showSaveEdits ? () => saveEdits() : undefined}
          incompleteSections={isReadOnly ? [] : missingRatingSections(form)}
          confirmSubmit={confirmSubmit}
        />
      </form>
      {isConfirming ? (
        <SubmitConfirmDialog
          confirmation="submit"
          actionBusy={isBusy}
          actionError={confirmationError}
          onClose={closeConfirmation}
          onConfirm={submitForm}
        />
      ) : null}
    </div>
  );
}

export default OnlineForm
