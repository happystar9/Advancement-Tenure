import { useState } from 'react'
import DossierUploadDropDialog from './dossier-upload-drop-dialog.jsx'
import DossierUploadInputs from './dossier-upload-inputs.jsx'
import stopRowToggle from '../../../lib/dossier/explorer/stop-row-toggle.js'

function buttonLabel(isSaving, actionLabel) {
  if (isSaving) {
    return actionLabel === 'Update' ? 'Updating...' : 'Uploading...'
  }

  return actionLabel === 'Update' ? 'Update' : 'Upload'
}

function DossierUploadButton({
  fileInputRef,
  folderInputRef,
  isSaving,
  errorMessage,
  canUpload,
  actionLabel = 'Upload',
  isSingleFile = false,
  onPickFiles,
  onPickFolder,
  onDropItems,
  onFileChange,
  onFolderChange,
}) {
  const [isChooserOpen, setIsChooserOpen] = useState(false)

  function choose(pick) {
    setIsChooserOpen(false)
    pick()
  }

  function dropItems(dataTransfer) {
    setIsChooserOpen(false)
    onDropItems(dataTransfer)
  }

  return (
    <div className="inline-flex flex-col items-end" onClick={stopRowToggle} onMouseDown={stopRowToggle}>
      <button
        type="button"
        onClick={(event) => {
          event.preventDefault()
          stopRowToggle(event)

          if (isSingleFile) {
            onPickFiles()
            return
          }

          setIsChooserOpen(true)
        }}
        disabled={isSaving || !canUpload}
        className="cursor-pointer rounded-lg bg-badger-700 px-2.5 py-1 text-[10px] font-semibold text-white hover:bg-badger-800 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {buttonLabel(isSaving, actionLabel)}
      </button>
      {errorMessage ? <p className="mt-1 text-[10px] text-red-700">{errorMessage}</p> : null}
      {isChooserOpen ? (
        <DossierUploadDropDialog
          actionLabel={actionLabel}
          onClose={() => setIsChooserOpen(false)}
          onFiles={() => choose(onPickFiles)}
          onFolder={() => choose(onPickFolder)}
          onDrop={dropItems}
        />
      ) : null}
      <DossierUploadInputs
        fileInputRef={fileInputRef}
        folderInputRef={folderInputRef}
        isSingleFile={isSingleFile}
        onFileChange={onFileChange}
        onFolderChange={onFolderChange}
      />
    </div>
  )
}

export default DossierUploadButton
