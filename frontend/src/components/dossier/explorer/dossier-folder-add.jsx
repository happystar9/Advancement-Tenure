import useDossierUploadPicker from '../../../hooks/dossier/use-dossier-upload-picker.js'
import DossierUploadButton from '../upload/dossier-upload-button.jsx'

function DossierFolderAdd({
  categoryId,
  folderId = null,
  onAdd,
  isUploading = false,
  uploadError = '',
  actionLabel = 'Upload',
  isSingleFile = false,
}) {
  const picker = useDossierUploadPicker({ onAdd, categoryId, folderId })

  return (
    <DossierUploadButton
      fileInputRef={picker.fileInputRef}
      folderInputRef={picker.folderInputRef}
      isSaving={picker.isSaving || isUploading}
      errorMessage={picker.errorMessage || uploadError}
      canUpload={Boolean(onAdd)}
      actionLabel={actionLabel}
      isSingleFile={isSingleFile}
      onPickFiles={picker.pickFiles}
      onPickFolder={picker.pickFolder}
      onDropItems={picker.handleDroppedItems}
      onFileChange={picker.handleFileChange}
      onFolderChange={picker.handleFolderChange}
    />
  )
}

export default DossierFolderAdd
