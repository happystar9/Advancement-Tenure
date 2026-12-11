import ImpressionAddendum from '../online-form/impression-addendum.jsx'
import FormCFields from './form-c-fields.jsx'
import DueStamp from '../due-stamp.jsx'
import FORM_SHELL_CLASS from '../form-shell-class.js'
import FormNoticeBlock from '../online-form/form-notice-block.jsx'
import { FORM_CONTENT } from '../../../lib/fet-forms/shared/form-data.js'
import useFormCShell, { scrollToField } from '../../../hooks/fet-forms/forms/use-form-c-shell.js'
import { FORM_C_TYPES } from '../../../lib/fet-forms/form-c-types.js'
import { COMPACT_SECONDARY_BUTTON, PRIMARY_BUTTON } from '../../button-styles.js'
import Spinner from '../../spinner.jsx'

function TeachingModalitySelect({ formType, isBusy, onChange }) {
  return (
    <select
      aria-label="Teaching modality"
      value={formType}
      onChange={(event) => onChange(event.target.value)}
      disabled={isBusy}
      className="cursor-pointer rounded-xl border-2 border-blue-600 bg-white px-3 py-2 text-sm disabled:opacity-60"
    >
      {FORM_C_TYPES.map((item) => (
        <option key={item.id} value={item.id}>{item.listLabel}</option>
      ))}
    </select>
  )
}

function FormCTitleBar({
  title,
  formType,
  isBusy,
  showModality,
  onModalityChange,
  onCancel,
  hideBack,
  onBack,
  dueDate,
  isDueDone,
  isDueOverdue,
}) {
  const showActions = Boolean(onCancel) || !hideBack

  return (
    <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-3 border-b border-badger-200 pb-4 pt-3">
      <div />
      <div className="flex flex-wrap items-center justify-center gap-3">
        <h1 className="text-center text-base font-semibold">{title}</h1>
        {showModality ? (
          <TeachingModalitySelect
            formType={formType}
            isBusy={isBusy}
            onChange={onModalityChange}
          />
        ) : null}
      </div>
      <div className="flex items-center justify-end gap-3">
        {showActions ? (
          <>
            {onCancel ? (
              <button type="button" onClick={onCancel} disabled={isBusy} className={COMPACT_SECONDARY_BUTTON}>
                Cancel
              </button>
            ) : null}
            {!hideBack ? (
              <button type="button" onClick={onBack} className={COMPACT_SECONDARY_BUTTON}>
                Back
              </button>
            ) : null}
          </>
        ) : null}
        <DueStamp value={dueDate} isDone={isDueDone} isOverdue={isDueOverdue} />
      </div>
    </div>
  )
}

function MissingRequiredFields({ fields }) {
  if (fields.length === 0) {
    return null
  }

  return (
    <p role="status" className="max-w-xl text-right text-sm text-red-700">
      {fields.map((field, index) => (
        <span key={field.id}>
          {index > 0 ? ', ' : ''}
          <button
            type="button"
            onClick={() => scrollToField(field.id)}
            className="cursor-pointer underline"
          >
            {field.label}
          </button>
        </span>
      ))}
    </p>
  )
}

function FormCFooter({
  error,
  notice,
  isError,
  saveError,
  isReadOnly,
  isBusy,
  isSaving,
  missingFields,
}) {
  return (
    <>
      <FormNoticeBlock error={error} notice={notice} isError={isError} saveError={saveError} />
      {isReadOnly ? null : (
        <div className="mt-5 flex flex-wrap items-end justify-end gap-4">
          <MissingRequiredFields fields={missingFields} />
          <button
            type="submit"
            disabled={isBusy}
            className={`${PRIMARY_BUTTON} inline-flex items-center gap-2`}
          >
            <Spinner isActive={isSaving} />
            {isSaving ? 'Submitting...' : FORM_CONTENT.observation.submitLabel}
          </button>
        </div>
      )}
    </>
  )
}

function FormCShell({
  formType,
  content,
  facultyName,
  reviewerName,
  payload,
  isReadOnly = false,
  isSaving = false,
  error = '',
  dueDate,
  isDueDone = false,
  isDueOverdue = false,
  onBack,
  hideBack = false,
  onCancel,
  onAutosave,
  onSubmit,
  onModalityChange,
  onRegisterFlush,
  renderToolbar,
  evidence = [],
  onAddEvidence,
  onRemoveEvidence,
  onViewEvidence,
  courseOptions = [],
}) {
  const shell = useFormCShell({
    formType,
    content,
    facultyName,
    payload,
    isReadOnly,
    isSaving,
    onBack,
    onCancel,
    onAutosave,
    onSubmit,
    onModalityChange,
    onRegisterFlush,
  })

  return (
    <>
    {renderToolbar?.({ flush: shell.flush })}
    <form
      onSubmit={shell.submit}
      className={FORM_SHELL_CLASS}
    >
      <FormCTitleBar
        title={content.title}
        formType={formType}
        isBusy={shell.isBusy}
        showModality={shell.showModality}
        onModalityChange={shell.changeModality}
        onCancel={onCancel && !isReadOnly ? shell.cancel : undefined}
        hideBack={hideBack}
        onBack={() => shell.goBack()}
        dueDate={dueDate}
        isDueDone={isDueDone}
        isDueOverdue={isDueOverdue}
      />
      <FormCFields
        content={content}
        form={shell.form}
        reviewerName={reviewerName}
        isReadOnly={isReadOnly}
        warnings={shell.fieldWarnings}
        courseOptions={courseOptions}
        onChange={shell.setForm}
        evidence={evidence}
        onAddEvidence={onAddEvidence}
        onRemoveEvidence={onRemoveEvidence}
        onViewEvidence={onViewEvidence}
      />
      <div className="mt-5">
        <ImpressionAddendum />
      </div>
      <FormCFooter
        error={error}
        notice={shell.notice}
        isError={shell.isError}
        saveError={shell.saveError}
        isReadOnly={isReadOnly}
        isBusy={shell.isBusy}
        isSaving={isSaving}
        missingFields={shell.missingFields}
      />
    </form>
    </>
  )
}

export default FormCShell
