import { useState } from 'react'
import FileDialog from '../../docs/file-dialog.jsx'
import DropSurface from '../../docs/drop-surface.jsx'
import { SECONDARY_BUTTON } from '../../docs/upload-styles.js'
import { DOSSIER_ALLOWED_TYPES } from '../../../lib/dossier/explorer/dossier-allowed-types.js'
import stopRowToggle from '../../../lib/dossier/explorer/stop-row-toggle.js'

// Drag events stop here so the folder row behind the dialog does not also handle them.
function holdDrag(event) {
  event.preventDefault()
  event.stopPropagation()
}

function defaultTitle(actionLabel) {
  return actionLabel === 'Update' ? 'Update files' : 'Upload files'
}

function DossierUploadDropDialog({
  actionLabel,
  title = defaultTitle(actionLabel),
  description = 'Drop files, folders, or both.',
  dropTitle = 'Drop files or folders here',
  allowedTypes = DOSSIER_ALLOWED_TYPES,
  hasFolderBrowse = true,
  children = null,
  closeLabel = 'Cancel',
  onClose,
  onFiles,
  onFolder,
  onDrop,
}) {
  const [isDragging, setIsDragging] = useState(false)

  function handleDragOver(event) {
    holdDrag(event)
    setIsDragging(true)
  }

  function handleDragLeave(event) {
    if (!event.currentTarget.contains(event.relatedTarget)) {
      setIsDragging(false)
    }
  }

  function handleDrop(event) {
    holdDrag(event)
    setIsDragging(false)
    onDrop(event.dataTransfer)
  }

  return (
    <div
      onClick={stopRowToggle}
      onMouseDown={stopRowToggle}
      onDragEnter={handleDragOver}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      <FileDialog title={title} description={description} onClose={onClose}>
        <div className="mt-4">
          <DropSurface
            title={dropTitle}
            allowedTypes={allowedTypes}
            isDragging={isDragging}
            onActivate={onFiles}
          />
        </div>
        {children}
        <div className={`mt-4 flex items-center gap-2 ${hasFolderBrowse ? 'justify-between' : 'justify-end'}`}>
          {hasFolderBrowse ? (
            <button
              type="button"
              onClick={onFolder}
              className="cursor-pointer text-xs font-medium text-badger-700 underline hover:text-badger-800"
            >
              Browse for a folder instead
            </button>
          ) : null}
          <button
            type="button"
            onClick={onClose}
            className={SECONDARY_BUTTON}
          >
            {closeLabel}
          </button>
        </div>
      </FileDialog>
    </div>
  )
}

export default DossierUploadDropDialog
