import DossierUploadDropDialog from '../../dossier/upload/dossier-upload-drop-dialog.jsx'
import DossierUploadInputs from '../../dossier/upload/dossier-upload-inputs.jsx'
import useDossier from '../../../hooks/dossier/use-dossier.js'
import useDossierUploadPicker from '../../../hooks/dossier/use-dossier-upload-picker.js'
import useAaUpload, { useAaTablesRefresh } from '../../../hooks/admin/use-aa-upload.js'
import useToast from '../../../hooks/use-toast.js'
import ProgressBar from '../../progress-bar.jsx'
import AaFileList from './aa-file-list.jsx'
import { filesFrom, savedMessage } from '../../../lib/admin/aa-upload/upload-payload-files.js'

function UploadStatus({ isSaving, errorMessage }) {
  if (isSaving) {
    return (
      <div className="mt-3 grid gap-1">
        <p className="text-xs text-gray-500">Uploading...</p>
        <ProgressBar isActive={isSaving} label="Uploading" />
      </div>
    )
  }

  if (errorMessage) {
    return <p className="mt-3 text-xs text-red-700">{errorMessage}</p>
  }

  return null
}

// Other roles reuse this dialog for their own section by passing onUploadFiles; canDelete hides removal they cannot do.
function AaUploadDialog({ section, viewer, facultyId, facultyName = '', onClose, onUploaded, onUploadFiles, canDelete = true }) {
  const aaUpload = useAaUpload(viewer, section)
  const showToast = useToast()
  const dossier = useDossier(facultyId)
  const refreshAaTables = useAaTablesRefresh()

  async function handleAdd(payload) {
    const files = filesFrom(payload)

    if (onUploadFiles) {
      await onUploadFiles({ facultyId, files, categories: dossier.categories })
    } else {
      await aaUpload({ facultyId, files })
    }

    await dossier.refresh()
    showToast(savedMessage(files.length))
    onUploaded?.()
  }

  async function handleDelete(docId) {
    await dossier.removeDoc(docId)
    await refreshAaTables()
  }

  const picker = useDossierUploadPicker({ onAdd: handleAdd, isFolderRefused: section.isFilesOnly })
  const owner = facultyName ? `${facultyName}'s dossier` : 'the faculty member\'s dossier'
  const dropHint = section.isFilesOnly ? 'Drop files.' : 'Drop files, folders, or both.'

  return (
    <>
      <DossierUploadDropDialog
        actionLabel="Upload"
        title={section.uploadLabel}
        description={`Adds to ${owner} under ${section.category}. ${dropHint}`}
        dropTitle={section.isFilesOnly ? 'Drop files here' : undefined}
        allowedTypes={section.isFilesOnly ? [] : undefined}
        hasFolderBrowse={!section.isFilesOnly}
        closeLabel="Close"
        onClose={onClose}
        onFiles={picker.pickFiles}
        onFolder={picker.pickFolder}
        onDrop={picker.handleDroppedItems}
      >
        <UploadStatus isSaving={picker.isSaving} errorMessage={picker.errorMessage} />
        <AaFileList
          section={section}
          categories={dossier.categories}
          isLoading={dossier.isLoading}
          hasError={dossier.hasError}
          onDelete={canDelete ? handleDelete : undefined}
        />
      </DossierUploadDropDialog>
      <DossierUploadInputs
        fileInputRef={picker.fileInputRef}
        folderInputRef={picker.folderInputRef}
        onFileChange={picker.handleFileChange}
        onFolderChange={picker.handleFolderChange}
      />
    </>
  )
}

export { UploadStatus }
export default AaUploadDialog
