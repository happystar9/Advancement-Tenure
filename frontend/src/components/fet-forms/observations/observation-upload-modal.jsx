import { useState } from 'react'
import FileDialog from '../../docs/file-dialog.jsx'
import FileDropZone from '../../docs/file-drop-zone.jsx'
import SelectedFiles from '../../docs/selected-files.jsx'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../docs/upload-styles.js'
import { isAllowedFileType } from '../../../lib/docs/allowed-file-type.js'
import InfoButton from '../../info-button.jsx'
import ProgressBar from '../../progress-bar.jsx'
import { FORM_ALLOWED_TYPES } from '../../../lib/fet-forms/shared/form-data.js'
import { FORM_C_TYPE_INFO, FORM_C_TYPES } from '../../../lib/fet-forms/form-c-types.js'

function fileKey(file) {
  return `${file.name}-${file.size}-${file.lastModified}`
}

function ObservationUploadModal({ onClose, onSubmit }) {
  const [formType, setFormType] = useState('')
  const [files, setFiles] = useState([])
  const [isSaving, setIsSaving] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const isReady = Boolean(formType) && files.length > 0
  const isSavingBlocked = isSaving || !isReady

  function handleSelect(selection) {
    const selected = selection.kind === 'file' ? [selection.file] : selection.files ?? []
    const valid = selected.filter((file) => isAllowedFileType(file, FORM_ALLOWED_TYPES))
    setErrorMessage(valid.length !== selected.length ? 'Only PDF and DOCX files can be added.' : '')
    setFiles((current) => [...current, ...valid.filter((file) => !current.some(
      (existing) => fileKey(existing) === fileKey(file),
    ))])
  }

  async function handleSubmit(event) {
    event.preventDefault()

    if (isSavingBlocked) {
      return
    }

    setIsSaving(true)
    setErrorMessage('')

    try {
      for (const file of files) {
        await onSubmit(file, formType)
        setFiles((current) => current.filter((pending) => pending !== file))
      }
      onClose()
    } catch (error) {
      const message = error instanceof Error ? error.message : ''

      setErrorMessage(message || 'Could not upload. Check the details and try again.')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <FileDialog
      title="Upload course observation"
      description="Choose the form type for these observations, then add one or more PDF or DOCX files."
      onClose={() => { if (!isSaving) onClose() }}
    >
      <form className="mt-4 grid gap-4" onSubmit={handleSubmit}>
        <div>
          <div className="flex items-center gap-2">
            <p className="text-sm font-medium text-badger-700">What form are these observations?</p>
            <InfoButton
              label="About Form C types"
              title="C1, C2, and C3"
              text={FORM_C_TYPE_INFO}
              opensRight
            />
          </div>
          <div className="mt-2 flex flex-wrap gap-2">
            {FORM_C_TYPES.map((item) => (
              <button
                key={item.id}
                type="button"
                disabled={isSaving}
                onClick={() => setFormType(item.id)}
                className={`cursor-pointer rounded-xl px-4 py-2 text-sm font-semibold ${
                  formType === item.id
                    ? 'bg-badger-700 text-white'
                    : 'bg-white text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50'
                }`}
              >
                {item.uploadLabel}
              </button>
            ))}
          </div>
        </div>
        {formType ? (
          <>
            <FileDropZone
              allowedTypes={FORM_ALLOWED_TYPES}
              multiple
              disabled={isSaving}
              file={null}
              folderFiles={[]}
              onSelect={handleSelect}
              onClear={() => setFiles([])}
            />
            <SelectedFiles
              items={files.map((file) => ({ key: fileKey(file), name: file.name }))}
              onRemove={(key) => setFiles((current) => current.filter((pending) => fileKey(pending) !== key))}
              isDisabled={isSaving}
            />
          </>
        ) : null}
        {errorMessage ? <p className="text-sm text-red-700">{errorMessage}</p> : null}
        <ProgressBar isActive={isSaving} label="Uploading" />
        <div className="flex justify-end gap-2">
          <button
            type="submit"
            disabled={isSavingBlocked}
            className={PRIMARY_BUTTON}
          >
            {isSaving ? 'Saving...' : 'Add'}
          </button>
          <button
            type="button"
            disabled={isSaving}
            onClick={onClose}
            className={SECONDARY_BUTTON}
          >
            Cancel
          </button>
        </div>
      </form>
    </FileDialog>
  )
}

export default ObservationUploadModal
