import { useState } from 'react'
import useAsyncAction from '../../hooks/use-async-action.js'
import FileUploadFields from './file-upload-fields.jsx'
import ProgressBar from '../progress-bar.jsx'
import { flattenFolderOptions } from '../../lib/upload/file-upload-options.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from './upload-styles.js'

function FileUploadForm({
  allowedTypes = [],
  categories,
  showFolderSelect = false,
  onClose,
  onAdd,
  submitLabel = 'Add',
  confirmationLabel,
  blockedMessage = '',
  shouldUploadOnSelect = false,
}) {
  const [isConfirmed, setIsConfirmed] = useState(false)
  const [categoryId, setCategoryId] = useState(categories?.[0]?.id ?? '')
  const [folderId, setFolderId] = useState('')
  const [file, setFile] = useState(null)
  const [folderFiles, setFolderFiles] = useState([])
  const [folderName, setFolderName] = useState('')
  const saveAction = useAsyncAction(onAdd, 'Could not upload. Check the details and try again.')
  const isSaving = saveAction.isPending
  const errorMessage = saveAction.errorMessage

  const selectedCategory = categories?.find((category) => category.id === Number(categoryId))
  const parentFolderId = folderId ? Number(folderId) : null
  const hasUpload = Boolean(file) || folderFiles.length > 0
  const isReady =
    (!categories || Boolean(categoryId)) && (hasUpload || folderName.trim().length > 0)
  const isSavingBlocked =
    isSaving || !isReady || Boolean(blockedMessage) || (Boolean(confirmationLabel) && !isConfirmed)

  function uploadPayload(pickedFile, pickedFolderFiles) {
    if (pickedFolderFiles.length > 0) {
      return { kind: 'disk-folder', categoryId, parentFolderId, files: pickedFolderFiles }
    }

    if (pickedFile) {
      return {
        kind: 'file',
        categoryId: categories ? categoryId : undefined,
        folderId: parentFolderId,
        file: pickedFile,
      }
    }

    return { kind: 'empty-folder', categoryId, parentFolderId, name: folderName.trim() }
  }

  function handleSelect(selection) {
    setIsConfirmed(false)
    const pickedFile = selection.kind === 'disk-folder' ? null : selection.file
    const pickedFolderFiles = selection.kind === 'disk-folder' ? selection.files : []

    setFile(pickedFile)
    setFolderFiles(pickedFolderFiles)

    if (shouldUploadOnSelect) {
      save(uploadPayload(pickedFile, pickedFolderFiles))
    }
  }

  async function handleSubmit(event) {
    event.preventDefault()

    if (isSavingBlocked) {
      return
    }

    await save(uploadPayload(file, folderFiles))
  }

  async function save(payload) {
    const outcome = await saveAction.run(payload)

    if (outcome.isOk) {
      onClose()
    }
  }

  return (
    <form className="mt-4 grid gap-4" onSubmit={handleSubmit}>
      <FileUploadFields
        allowedTypes={allowedTypes}
        categories={categories}
        categoryId={categoryId}
        onCategoryChange={(event) => {
          setCategoryId(Number(event.target.value))
          setFolderId('')
        }}
        showFolderSelect={showFolderSelect}
        folderId={folderId}
        onFolderChange={(event) => setFolderId(event.target.value)}
        folderOptions={flattenFolderOptions(selectedCategory?.folders ?? [])}
        folderName={folderName}
        onFolderNameChange={(event) => setFolderName(event.target.value)}
        file={file}
        folderFiles={folderFiles}
        onSelect={handleSelect}
        isDisabled={isSaving}
        onClear={() => {
          setFile(null)
          setFolderFiles([])
        }}
      />

      {errorMessage ? (
        <p className="text-sm text-red-700">{errorMessage}</p>
      ) : null}

      {confirmationLabel ? (
        <label className="flex cursor-pointer items-start gap-2 text-sm text-gray-600">
          <input type="checkbox" checked={isConfirmed} onChange={(event) => setIsConfirmed(event.target.checked)} className="mt-1 cursor-pointer accent-orange-600" />
          {confirmationLabel}
        </label>
      ) : null}

      <ProgressBar isActive={isSaving} label={shouldUploadOnSelect ? 'Uploading' : 'Saving'} />

      <div className="flex items-center justify-end gap-2">
        {blockedMessage ? (
          <p className="mr-auto text-xs text-red-700">{blockedMessage}</p>
        ) : null}
        {shouldUploadOnSelect && isSaving ? (
          <p className="mr-auto text-xs text-gray-500">Uploading...</p>
        ) : null}
        {shouldUploadOnSelect ? null : (
          <button
            type="submit"
            disabled={isSavingBlocked}
            className={PRIMARY_BUTTON}
          >
            {isSaving ? 'Saving...' : submitLabel}
          </button>
        )}
        <button
          type="button"
          onClick={onClose}
          className={SECONDARY_BUTTON}
        >
          Cancel
        </button>
      </div>
    </form>
  )
}

export default FileUploadForm
