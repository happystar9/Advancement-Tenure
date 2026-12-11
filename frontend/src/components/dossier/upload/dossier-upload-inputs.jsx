import { useEffect } from 'react'
import { acceptFromTypes } from '../../../lib/upload/file-upload-options.js'
import { DOSSIER_ALLOWED_TYPES } from '../../../lib/dossier/explorer/dossier-allowed-types.js'
import stopRowToggle from '../../../lib/dossier/explorer/stop-row-toggle.js'

// The hidden file and folder pickers behind every dossier upload.
function DossierUploadInputs({ fileInputRef, folderInputRef, isSingleFile = false, onFileChange, onFolderChange }) {
  useEffect(() => {
    folderInputRef.current?.setAttribute('webkitdirectory', '')
    folderInputRef.current?.setAttribute('directory', '')
  }, [folderInputRef])

  return (
    <>
      <input
        ref={fileInputRef}
        type="file"
        accept={acceptFromTypes(DOSSIER_ALLOWED_TYPES)}
        multiple={isSingleFile ? undefined : true}
        className="hidden"
        onChange={onFileChange}
        onClick={stopRowToggle}
      />
      <input
        ref={folderInputRef}
        type="file"
        multiple
        className="hidden"
        onChange={onFolderChange}
        onClick={stopRowToggle}
      />
    </>
  )
}

export default DossierUploadInputs
