import { useEffect, useRef, useState } from 'react'
import useAsyncAction from '../use-async-action.js'
import { hasDroppedFolder, mixedSelectionFromDataTransfer } from '../../lib/upload/file-drop-items.js'
import uploadPayload from '../../lib/upload/dossier-upload-payload.js'
import { canPickDirectory, pickDirectoryFiles } from '../../lib/upload/pick-dossier-folder.js'
import selectionFromFiles from '../../lib/upload/selection-from-files.js'

const FOLDER_CANCEL_RESET_MS = 300
const FOLDER_REFUSED_MESSAGE = 'Folders cannot be uploaded here. Drop the files themselves instead.'

// Turns picked files, a picked folder, or a drop into one upload payload for onAdd.
// With isFolderRefused, a drop that holds any folder uploads nothing and shows an error.
function useDossierUploadPicker({ onAdd, categoryId = null, folderId = null, isFolderRefused = false }) {
  const fileInputRef = useRef(null)
  const folderInputRef = useRef(null)
  const ignoreFolderChangeRef = useRef(false)
  const [readError, setReadError] = useState('')
  const uploadAction = useAsyncAction(onAdd, 'Could not upload.')
  const errorMessage = readError || uploadAction.errorMessage

  useEffect(() => {
    const input = folderInputRef.current

    if (!input) {
      return undefined
    }

    function rememberFolderCancel(event) {
      ignoreFolderChangeRef.current = true
      event.target.value = ''

      window.setTimeout(() => {
        ignoreFolderChangeRef.current = false
      }, FOLDER_CANCEL_RESET_MS)
    }

    input.addEventListener('cancel', rememberFolderCancel)

    return () => {
      input.removeEventListener('cancel', rememberFolderCancel)
    }
  }, [])

  function showReadError(message) {
    uploadAction.clearError()
    setReadError(message)
  }

  async function uploadSelection(selection) {
    if (!selection || uploadAction.isPending || !onAdd) {
      return
    }

    if (selection.kind === 'disk-folder' && selection.files.length === 0) {
      return
    }

    setReadError('')
    await uploadAction.run(uploadPayload(selection, categoryId, folderId))
  }

  async function pickFolder() {
    if (!canPickDirectory()) {
      folderInputRef.current?.click()
      return
    }

    try {
      const files = await pickDirectoryFiles()

      if (files.length === 0) {
        showReadError('That folder has no files.')
        return
      }

      uploadSelection({ kind: 'disk-folder', files })
    } catch (error) {
      if (error?.name === 'AbortError') {
        return
      }

      showReadError(error?.message || 'Could not read that folder.')
    }
  }

  async function handleDroppedItems(dataTransfer) {
    if (isFolderRefused && hasDroppedFolder(dataTransfer)) {
      showReadError(FOLDER_REFUSED_MESSAGE)
      return
    }

    try {
      const selection = await mixedSelectionFromDataTransfer(dataTransfer)

      if (!selection) {
        showReadError('No files found to upload.')
        return
      }

      uploadSelection(selection)
    } catch (error) {
      showReadError(error?.message || 'Could not read what was dropped.')
    }
  }

  function handlePickedFiles(event, isFolder) {
    const selection = selectionFromFiles(event.target.files, { isFolder })

    event.target.value = ''

    if (!isFolder) {
      if (selection) {
        uploadSelection(selection)
      }

      return
    }

    window.setTimeout(() => {
      if (ignoreFolderChangeRef.current) {
        ignoreFolderChangeRef.current = false
        return
      }

      if (!selection) {
        showReadError('That folder has no files.')
        return
      }

      uploadSelection(selection)
    }, 0)
  }

  return {
    fileInputRef,
    folderInputRef,
    isSaving: uploadAction.isPending,
    errorMessage,
    pickFiles: () => fileInputRef.current?.click(),
    pickFolder,
    handleDroppedItems,
    handleFileChange: (event) => handlePickedFiles(event, false),
    handleFolderChange: (event) => handlePickedFiles(event, true),
  }
}

export default useDossierUploadPicker
