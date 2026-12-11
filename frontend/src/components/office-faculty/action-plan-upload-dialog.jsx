import useDossier from '../../hooks/dossier/use-dossier.js'
import useDossierUploadPicker from '../../hooks/dossier/use-dossier-upload-picker.js'
import useActionPlanUpload from '../../hooks/office-faculty/use-action-plan-upload.js'
import useToast from '../../hooks/use-toast.js'
import {
  ACTION_PLAN_LABEL,
  ACTION_PLAN_TITLE,
  actionPlanCategory,
  actionPlanItems,
} from '../../lib/office-faculty/action-plan-folders.js'
import { filesFrom, savedMessage } from '../../lib/admin/aa-upload/upload-payload-files.js'
import { UploadStatus } from '../admin/aa-upload/aa-upload-dialog.jsx'
import DossierUploadDropDialog from '../dossier/upload/dossier-upload-drop-dialog.jsx'
import DossierUploadInputs from '../dossier/upload/dossier-upload-inputs.jsx'
import DossierFileList from '../docs/dossier-file-list.jsx'

// A chair or dean adds and reviews a faculty member's action plan files.
function ActionPlanUploadDialog({ viewer, facultyId, facultyName = '', onClose }) {
  const dossier = useDossier(facultyId)
  const showToast = useToast()
  const uploadActionPlan = useActionPlanUpload(viewer)
  const category = actionPlanCategory(dossier.categories)

  async function addPlanFiles(payload) {
    const files = filesFrom(payload)

    await uploadActionPlan({ facultyId, files, categories: dossier.categories })
    await dossier.refresh()
    showToast(savedMessage(files.length))
  }

  const planPicker = useDossierUploadPicker({ onAdd: addPlanFiles })
  const owner = facultyName ? `${facultyName}'s dossier` : 'the faculty member\'s dossier'

  return (
    <>
      <DossierUploadDropDialog
        actionLabel="Upload"
        title={ACTION_PLAN_TITLE}
        description={`Adds to ${owner} under ${ACTION_PLAN_LABEL}. Drop files, folders, or both.`}
        closeLabel="Close"
        onClose={onClose}
        onFiles={planPicker.pickFiles}
        onFolder={planPicker.pickFolder}
        onDrop={planPicker.handleDroppedItems}
      >
        <UploadStatus isSaving={planPicker.isSaving} errorMessage={planPicker.errorMessage} />
        <DossierFileList
          title={`In ${ACTION_PLAN_LABEL}`}
          items={actionPlanItems(category)}
          isLoading={dossier.isLoading}
          hasError={dossier.hasError}
          emptyLabel={`No files in ${ACTION_PLAN_LABEL} yet.`}
        />
      </DossierUploadDropDialog>
      <DossierUploadInputs
        fileInputRef={planPicker.fileInputRef}
        folderInputRef={planPicker.folderInputRef}
        onFileChange={planPicker.handleFileChange}
        onFolderChange={planPicker.handleFolderChange}
      />
    </>
  )
}

export default ActionPlanUploadDialog
