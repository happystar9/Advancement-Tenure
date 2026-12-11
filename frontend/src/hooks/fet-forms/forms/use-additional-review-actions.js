import useToast from '../../use-toast.js'

function useAdditionalReviewActions({
  runWork,
  back,
  setEntryMode,
  setUploadMode,
  setActionError,
  onSubmitAdditional,
  onSubmitAdditionalFile,
  onUploadAdditionalFile,
  onDeleteAdditional,
}) {
  const showToast = useToast()

  async function submitAdditionalForm(payload) {
    await runWork({
      work: () => onSubmitAdditional(payload),
      errorFallback: 'Could not submit the additional review.',
    })
    showToast?.('Additional review submitted.')
    back()
  }

  async function saveAdditionalUpload(file) {
    await runWork({
      errorFallback: 'Could not save the document.',
      work: async () => {
        if (onSubmitAdditionalFile) {
          await onSubmitAdditionalFile(file)
        } else {
          await onUploadAdditionalFile(file)
        }
        setEntryMode('choose')
        setUploadMode(null)
        if (onSubmitAdditionalFile) {
          showToast?.('Additional review submitted.')
        } else {
          showToast?.('Additional review saved.')
        }
      },
    })
  }

  async function deleteAdditionalDraft() {
    try {
      await runWork({
        work: () => onDeleteAdditional(),
        errorFallback: 'Could not delete the additional review.',
      })
      showToast?.('Additional review draft deleted.')
    } catch (failure) {
      setActionError(failure.message || 'Could not delete the additional review.')
    }
  }

  return { submitAdditionalForm, saveAdditionalUpload, deleteAdditionalDraft }
}

export default useAdditionalReviewActions
