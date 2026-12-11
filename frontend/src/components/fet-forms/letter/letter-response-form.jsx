import FileUploadModal from '../../docs/file-upload-modal.jsx'
import { DOSSIER_ALLOWED_TYPES } from '../../../lib/dossier/explorer/dossier-allowed-types.js'
import { letterResponseEditorKey } from '../../../lib/fet-forms/letter/letter-response.js'
import useLetterResponseForm from '../../../hooks/fet-forms/letter/use-letter-response-form.js'
import LetterResponseCard from './letter-response-card.jsx'
import { PencilIcon } from './letter-icons.jsx'
import LetterUploadButton from './letter-upload-button.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'
import Spinner from '../../spinner.jsx'

const EDIT_LINK = 'cursor-pointer text-sm font-semibold text-badger-700 hover:text-badger-800'

const SECONDARY =
  'cursor-pointer rounded-xl px-4 py-2 text-sm text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50 disabled:cursor-not-allowed disabled:opacity-50'

function LetterResponseForm(props) {
  const record = props.mine

  return (
    <LetterResponseEditor
      key={letterResponseEditorKey(record ?? { id: null, isSubmitted: false })}
      {...props} />
  )
}

function LetterResponseEditor({
  variant,
  roleLabel = '',
  canWrite,
  packetLockReason = null,
  mine,
  isLoading,
  actionError,
  onSaveDraft,
  onAutosave,
  onSubmit,
  onUploadFile,
  onRemoveFile,
  onViewFile,
}) {
  const form = useLetterResponseForm({
    variant,
    roleLabel,
    canWrite,
    packetLockReason,
    mine,
    onSaveDraft,
    onAutosave,
    onSubmit,
    onUploadFile,
    onRemoveFile,
  })
  const errorMessage = actionError || form.autosaveError

  return (
    <div className="grid gap-2">
      {errorMessage ? (
        <p role="status" className="text-sm text-red-700">
          {errorMessage}
        </p>
      ) : null}
      <ComposerBody
        form={form}
        canWrite={canWrite}
        isLoading={isLoading}
        onViewFile={onViewFile} />
      {form.isUploadOpen ? (
        <FileUploadModal
          title={form.copy.uploadTitle}
          description={form.copy.uploadDescription}
          allowedTypes={DOSSIER_ALLOWED_TYPES}
          onClose={form.closeUpload}
          onAdd={form.addFile}
          shouldUploadOnSelect />
      ) : null}
    </div>
  )
}

function ComposerBody({ form, canWrite, isLoading, onViewFile }) {
  if (form.isSavedView) {
    return (
      <LetterResponseCard
        title={form.copy.savedTitle}
        item={form.record}
        onViewFile={onViewFile}
        action={canWrite ? <SavedResponseActions form={form} /> : null} />
    )
  }

  if (form.isAwaiting && form.record.id) {
    return <LetterResponseCard title={form.copy.savedTitle} item={form.record} onViewFile={onViewFile} />
  }

  const heading = form.copy.heading ? (
    <div>
      <p className="text-sm font-semibold text-badger-800">{form.copy.heading}</p>
      <p className="mt-0.5 text-xs text-gray-500">{form.copy.headingHint}</p>
    </div>
  ) : null

  if (form.isExpanded && !form.isAwaiting) {
    return (
      <>
        {heading}
        <ExpandedComposer form={form} isLoading={isLoading} onViewFile={onViewFile} />
      </>
    )
  }

  return (
    <>
      {heading}
      <CollapsedComposer form={form} isLoading={isLoading} />
    </>
  )
}

function SavedResponseActions({ form }) {
  if (form.isSubmittedView) {
    return (
      <button type="button" onClick={form.startEdit} className={`${EDIT_LINK} mt-3`}>
        {form.copy.editLabel}
      </button>
    )
  }

  return (
    <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
      <SubmitButton form={form} />
      <button type="button" onClick={form.startEdit} className={EDIT_LINK}>
        Edit draft
      </button>
    </div>
  )
}

function submitLabel(form) {
  return form.isSubmitting ? 'Submitting...' : form.copy.submitLabel
}

function SubmitButton({ form }) {
  return (
    <button
      type="button"
      disabled={!form.canSubmit || form.isSavingDraft}
      onClick={form.submit}
      className={`${PRIMARY_BUTTON} inline-flex items-center gap-2`}>
      <Spinner isActive={form.isSubmitting} />
      {submitLabel(form)}
    </button>
  )
}

function YouAvatar() {
  return (
    <span
      className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-orange-400 text-[11px] font-semibold text-badger-900"
      aria-hidden="true">
      You
    </span>
  )
}

function CollapsedComposer({ form, isLoading }) {
  const isDisabled = form.isAwaiting || isLoading

  return (
    <div className="flex flex-col gap-3 sm:flex-row">
      <button
        type="button"
        disabled={isDisabled}
        onClick={form.expand}
        className="flex min-h-56 min-w-0 flex-1 cursor-pointer items-start gap-3 rounded-xl border border-badger-200 bg-badger-50 px-3 py-2.5 text-left hover:border-badger-300 disabled:cursor-not-allowed disabled:opacity-60">
        <YouAvatar />
        <span className="min-w-0 flex-1 truncate pt-1.5 text-sm text-gray-500">
          {form.isAwaiting ? form.copy.awaitingPlaceholder : form.copy.writePlaceholder}
        </span>
        <PencilIcon className="mt-2 h-4 w-4 shrink-0 text-badger-600" />
      </button>
      <LetterUploadButton form={form} />
    </div>
  )
}

function ExpandedComposer({ form, isLoading, onViewFile }) {
  return (
    <div className="grid gap-3">
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="flex min-h-56 min-w-0 flex-1 items-start gap-3 rounded-xl border border-badger-200 bg-badger-50 px-3 py-2.5 focus-within:border-orange-500">
          <YouAvatar />
          <textarea
            autoFocus={form.shouldFocus}
            className="min-h-52 w-full flex-1 resize-y bg-transparent pt-1.5 text-sm text-badger-800 outline-none disabled:cursor-not-allowed disabled:opacity-60"
            disabled={isLoading}
            placeholder={form.copy.writePlaceholder}
            value={form.draft}
            onChange={(event) => form.setDraft(event.target.value)} />
        </div>
        <LetterUploadButton form={form} onViewFile={onViewFile} />
      </div>
      <div className="flex flex-wrap justify-end gap-2">
        <SubmitButton form={form} />
        {form.copy.showSaveDraft ? (
          <button type="button" disabled={form.isSubmitting || form.isSavingDraft} onClick={form.saveDraft} className={SECONDARY}>
            {form.isSavingDraft ? 'Saving...' : 'Save draft'}
          </button>
        ) : null}
      </div>
    </div>
  )
}

export default LetterResponseForm
