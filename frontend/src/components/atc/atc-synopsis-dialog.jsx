import { useState } from 'react'
import FileDialog from '../docs/file-dialog.jsx'
import FileDropZone from '../docs/file-drop-zone.jsx'
import { FIELD_FOCUS, PRIMARY_BUTTON, SECONDARY_BUTTON } from '../docs/upload-styles.js'
import { FORM_ALLOWED_TYPES } from '../../lib/fet-forms/shared/form-data.js'

function AtcSynopsisDialog({ savedText, savedFile, upload, saveText, onClose }) {
  const [text, setText] = useState(savedText)
  const [file, setFile] = useState(null)
  const [isSaving, setIsSaving] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const hasTextChange = text.trim() !== savedText
  const canSave = !isSaving && (hasTextChange || Boolean(file))

  function selectFile(selection) {
    if (selection.kind !== 'file') {
      setErrorMessage('Choose a single PDF or DOCX file, not a folder.')
      return
    }

    setErrorMessage('')
    setFile(selection.file)
  }

  async function handleSubmit(event) {
    event.preventDefault()

    if (!canSave) {
      return
    }

    setIsSaving(true)
    setErrorMessage('')

    try {
      if (file) {
        await upload.mutateAsync(file)
      }

      if (hasTextChange || file) {
        await saveText.mutateAsync(text)
      }

      onClose()
    } catch (error) {
      setErrorMessage(error instanceof Error && error.message ? error.message : 'Could not save the notes.')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <FileDialog title="Upload A&T Letter" description="Type notes, attach a file, or both. Admins can read them now. The Provost and the President can read them once the packet is sent." onClose={onClose}>
      <form className="mt-4 grid gap-4" onSubmit={handleSubmit}>
        <label className="grid gap-1.5 text-sm font-medium text-badger-700">
          Notes
          <textarea value={text} onChange={(event) => setText(event.target.value)} rows={6} maxLength={20000}
            placeholder="Summarize the reasoning from the A&T interview."
            className={`rounded-lg border border-badger-200 px-3 py-2 text-sm font-normal text-gray-800 ${FIELD_FOCUS}`} />
        </label>
        <div className="grid gap-1.5">
          <p className="text-sm font-medium text-badger-700">File</p>
          {savedFile && !file ? (
            <p className="text-xs text-gray-500">Current file: {savedFile.name}. Choosing a new file replaces it.</p>
          ) : null}
          <FileDropZone allowedTypes={FORM_ALLOWED_TYPES} file={file} folderFiles={[]} onSelect={selectFile}
            onClear={() => setFile(null)} />
        </div>
        {errorMessage ? <p role="alert" className="text-sm text-red-700">{errorMessage}</p> : null}
        <div className="flex items-center justify-end gap-2">
          <button type="submit" disabled={!canSave} className={PRIMARY_BUTTON}>{isSaving ? 'Saving...' : 'Save'}</button>
          <button type="button" onClick={onClose} className={SECONDARY_BUTTON}>Cancel</button>
        </div>
      </form>
    </FileDialog>
  )
}

export default AtcSynopsisDialog
