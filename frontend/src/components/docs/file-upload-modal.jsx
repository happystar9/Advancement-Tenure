import FileDialog from './file-dialog.jsx'
import FileUploadForm from './file-upload-form.jsx'

function FileUploadModal({ title, description, onClose, ...formProps }) {
  return (
    <FileDialog title={title} description={description} onClose={onClose}>
      <FileUploadForm onClose={onClose} {...formProps} />
    </FileDialog>
  )
}

export default FileUploadModal
