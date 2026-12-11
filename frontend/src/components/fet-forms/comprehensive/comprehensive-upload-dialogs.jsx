import FileUploadModal from '../../docs/file-upload-modal.jsx'
import { requireUploadFile } from '../../../lib/upload/file-upload-options.js'
import { FORM_ALLOWED_TYPES } from '../../../lib/fet-forms/shared/form-data.js'

function ComprehensiveUploadDialogs({ isFet = false, record, panel }) {
  return (
    <>
      {panel.uploadMode === 'upload' ? (
        <FileUploadModal
          title={record ? 'Replace comprehensive review draft' : 'Upload comprehensive review'}
          description={isFet
            ? 'Choose a completed PDF or DOCX. It will be saved as a draft; the FET lead submits it separately.'
            : 'Choose a completed PDF or DOCX.'}
          allowedTypes={FORM_ALLOWED_TYPES}
          submitLabel={isFet ? 'Save draft' : 'Submit review'}
          confirmationLabel={record ? 'Replace the current group review draft with this file.' : undefined}
          onClose={panel.closeUpload}
          onAdd={async (payload) => {
            await panel.saveUploadedFile(
              requireUploadFile(payload, 'Choose a PDF or DOCX file.'),
            )
          }}
        />
      ) : null}
      {isFet && panel.uploadMode === 'additional-upload' ? (
        <FileUploadModal
          title="Upload dissenting comprehensive review"
          description="Choose your completed PDF or DOCX. Confirm below to submit your dissenting review."
          submitLabel="Submit dissenting review"
          allowedTypes={FORM_ALLOWED_TYPES}
          onClose={panel.closeUpload}
          onAdd={async (payload) => {
            await panel.saveAdditionalUpload(
              requireUploadFile(payload, 'Choose a PDF or DOCX file.'),
            )
          }}
        />
      ) : null}
    </>
  )
}

export default ComprehensiveUploadDialogs
