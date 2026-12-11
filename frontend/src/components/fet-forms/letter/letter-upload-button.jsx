import { useState } from 'react'
import { dropZoneClass } from '../../docs/upload-styles.js'
import { DOSSIER_ALLOWED_TYPES } from '../../../lib/dossier/explorer/dossier-allowed-types.js'
import { isAllowedFileType } from '../../../lib/docs/allowed-file-type.js'
import ProgressBar from '../../progress-bar.jsx'
import CheckIcon from '../../icons/check-icon.jsx'
import { PaperclipIcon, UploadIcon, XIcon } from './letter-icons.jsx'

const ZONE_CLASS = 'flex flex-1 flex-col gap-2 rounded-xl border-2 border-dashed px-3 py-2.5 transition'

function zoneClass(isDragging, isDisabled) {
  return `${ZONE_CLASS} ${dropZoneClass({ isDragging, isDisabled })}`
}

function UploadedFiles({ files = [], onViewFile, onRemove, isRemoveDisabled }) {
  if (files.length === 0) {
    return null
  }

  return (
    <ul className="grid gap-1 border-t border-badger-200 pt-2">
      {files.map((file) => (
        <li key={file.docId} className="flex min-w-0 items-center gap-1">
          <button
            type="button"
            onClick={() => onViewFile(file.docId)}
            title={file.name}
            className="flex min-w-0 flex-1 cursor-pointer items-center gap-1.5 text-left text-xs font-semibold text-badger-700 hover:text-badger-800 hover:underline">
            <PaperclipIcon />
            <span className="truncate">{file.name}</span>
          </button>
          {onRemove ? (
            <button
              type="button"
              onClick={() => onRemove(file.docId)}
              disabled={isRemoveDisabled}
              aria-label={`Remove ${file.name}`}
              title="Remove file"
              className="shrink-0 cursor-pointer rounded p-0.5 text-gray-500 hover:bg-red-50 hover:text-red-700 disabled:cursor-not-allowed disabled:opacity-50">
              <XIcon />
            </button>
          ) : null}
        </li>
      ))}
    </ul>
  )
}

function uploadLabels(hasFile, isDragging, attachLabel, isUploading) {
  if (isUploading) {
    return { title: 'Uploading...' }
  }

  if (isDragging) {
    return { title: hasFile ? 'Drop to replace' : 'Drop to attach' }
  }

  if (hasFile) {
    return { title: 'File Uploaded', hint: 'Click or drag and drop to replace file' }
  }

  return { title: attachLabel, hint: 'Click or drag and drop to upload a file' }
}

function dropWarning(files, allowedFiles) {
  if (allowedFiles.length === 0 && files.length > 0) {
    return 'That file type is not allowed.'
  }

  if (files.length > 1) {
    return 'Only one file can be attached, so the first allowed file was used.'
  }

  return ''
}

function LetterUploadButton({ form, onViewFile }) {
  const [isDragging, setIsDragging] = useState(false)
  const [dropError, setDropError] = useState('')
  const isUploading = Boolean(form.isUploading)
  const isBusy = form.isAwaiting || isUploading
  const canDrop = !isBusy
  const files = form.record.attachments ?? []
  const hasFile = files.length > 0
  const labels = uploadLabels(hasFile, isDragging, form.copy.attachLabel, isUploading)

  function handleDragOver(event) {
    if (!canDrop) {
      return
    }

    event.preventDefault()
    setIsDragging(true)
  }

  function handleDragLeave(event) {
    if (!event.currentTarget.contains(event.relatedTarget)) {
      setIsDragging(false)
    }
  }

  async function handleDrop(event) {
    event.preventDefault()
    setIsDragging(false)

    if (!canDrop) {
      return
    }

    const droppedFiles = Array.from(event.dataTransfer.files ?? [])
    const allowedFiles = droppedFiles.filter((file) => isAllowedFileType(file, DOSSIER_ALLOWED_TYPES))

    setDropError(dropWarning(droppedFiles, allowedFiles))
    await form.dropFiles(allowedFiles)
  }

  return (
    <div className="flex flex-col gap-1 sm:w-48">
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={zoneClass(isDragging, isBusy)}>
        <button
          type="button"
          disabled={isBusy}
          onClick={form.openUpload}
          className="flex flex-1 cursor-pointer flex-col items-center justify-center gap-1 text-center text-sm font-semibold text-badger-800 disabled:cursor-not-allowed">
          <span className="inline-flex items-center gap-2">
            {hasFile && !isDragging ? <CheckIcon className="h-4 w-4 shrink-0" /> : <UploadIcon />}
            {labels.title}
          </span>
          {labels.hint ? (
            <span className="text-xs font-normal text-gray-500">{labels.hint}</span>
          ) : null}
        </button>
        <UploadedFiles
          files={files}
          onViewFile={onViewFile}
          onRemove={form.removeFile}
          isRemoveDisabled={isUploading || Boolean(form.isRemoving)} />
        <ProgressBar isActive={isUploading && !form.isUploadOpen} label="Uploading" />
      </div>
      {dropError ? <p className="text-xs text-red-700">{dropError}</p> : null}
    </div>
  )
}

export default LetterUploadButton
