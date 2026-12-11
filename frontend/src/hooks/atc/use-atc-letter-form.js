import { useState } from 'react'
import useFormAutosave from '../fet-forms/forms/use-form-autosave.js'
import { requireUploadFile } from '../../lib/upload/file-upload-options.js'
import useToast from '../use-toast.js'

function attachmentsFor(file) {
  return file ? [{ docId: file.id, name: file.name }] : []
}

// The A&T letter saves as A&T types or uploads, with no submit step. Admins, the Provost, and the President can read it once saved.
// The returned shape also covers what the shared letter upload drop zone reads.
function useAtcLetterForm(synopsis) {
  const [draft, setDraft] = useState(synopsis.text)
  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const showToast = useToast()
  const autosave = useFormAutosave(
    draft,
    (text) => synopsis.saveText.mutateAsync(text),
    true,
    () => showToast?.('A&T letter saved.'),
  )

  async function uploadFile(file) {
    await autosave.flush()
    await synopsis.upload.mutateAsync(file)
  }

  async function addFile(payload) {
    await uploadFile(requireUploadFile(payload, 'Choose a file to attach.'))
  }

  async function removeFile() {
    if (synopsis.remove.isPending) {
      return
    }

    try {
      await synopsis.remove.mutateAsync()
      showToast?.('File removed.')
    } catch {
      // The remove error is shown from the remove mutation.
    }
  }

  async function dropFiles(files) {
    if (files.length === 0 || synopsis.upload.isPending) {
      return
    }

    try {
      await uploadFile(files[0])
    } catch {
      // The upload error is shown from the upload mutation.
    }
  }

  return {
    draft,
    setDraft,
    errorMessage: autosave.error || synopsis.upload.error?.message || synopsis.remove.error?.message || '',
    isAwaiting: false,
    isUploading: synopsis.upload.isPending,
    isRemoving: synopsis.remove.isPending,
    record: { attachments: attachmentsFor(synopsis.file) },
    copy: { attachLabel: 'Upload A&T Letter' },
    removeFile,
    flush: autosave.flush,
    isUploadOpen,
    openUpload() {
      setIsUploadOpen(true)
    },
    closeUpload() {
      setIsUploadOpen(false)
    },
    addFile,
    dropFiles,
  }
}

export default useAtcLetterForm
