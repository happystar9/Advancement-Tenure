import useToast from '../../use-toast.js'

function useReviewFileActions({
  isFet,
  maySubmit,
  record,
  runWork,
  reopen,
  openMode,
  setEntryMode,
  setUploadMode,
  onSubmitFile,
  onUploadFile,
  onDeleteFile,
}) {
  const showToast = useToast()

  async function uploadNew() {
    if (record?.status === 'submitted') {
      await reopen({ silent: true })
    }

    openMode('upload')
  }

  async function deleteFile() {
    await runWork({
      work: onDeleteFile,
      notice: 'Uploaded PDF deleted.',
      errorFallback: 'Could not delete the uploaded PDF.',
    })
  }

  async function switchToOnline() {
    await runWork({
      errorFallback: 'Could not replace the uploaded PDF.',
      work: async () => {
        await onDeleteFile()
        openMode('new-online')
      },
    })
  }

  async function createNewOnline() {
    if (record?.source === 'file') {
      await switchToOnline()
      return
    }

    if (record?.status === 'submitted') {
      await reopen({ silent: true })
    }

    openMode('online')
  }

  async function saveUploadedFile(file) {
    await runWork({
      errorFallback: 'Could not save the document.',
      work: async () => {
        if (!isFet && maySubmit) {
          await onSubmitFile(file)
        } else {
          await onUploadFile(file)
        }
        setEntryMode('choose')
        setUploadMode(null)
        if (!isFet && maySubmit) {
          showToast?.('Review submitted.')
        }
      },
    })
  }

  return { uploadNew, deleteFile, switchToOnline, createNewOnline, saveUploadedFile }
}

export default useReviewFileActions
