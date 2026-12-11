import { useState } from 'react'
import { initialPayload, missingRatingSections, patchHeader, ratingWarnings } from '../../../lib/fet-forms/forms/online-form-state.js'
import { useSubmitNotice } from './use-submit-notice.js'
import useFormAutosave from './use-form-autosave.js'
import { formDSubmitError } from '../../../lib/fet-forms/forms/form-d-payload.js'
import useToast from '../../use-toast.js'

function useOnlineForm({
  facultyName,
  reviewerName,
  undergoing,
  payload,
  isSubmitted,
  submittedAt,
  isReadOnly,
  canSubmit,
  confirmSubmit,
  isSaving,
  onBack,
  onAutosave,
  onSubmit,
  onUpload,
}) {
  const { notice, isError, showError } = useSubmitNotice()
  const showToast = useToast()
  const [form, setForm] = useState(() => initialPayload('review', payload, {
    facultyName, reviewerName, undergoing, isSubmitted, submittedAt,
  }))
  const [isFinishing, setIsFinishing] = useState(false)
  const [showFieldWarnings, setShowFieldWarnings] = useState(false)
  const [isConfirming, setIsConfirming] = useState(false)
  const [confirmationError, setConfirmationError] = useState('')
  const isBusy = isSaving || isFinishing
  const { error: saveError, flush } = useFormAutosave(
    form,
    onAutosave,
    Boolean(onAutosave) && !isReadOnly,
    () => showToast?.('Changes saved'),
  )

  async function goBack() {
    if (isReadOnly) {
      onBack()
    } else {
      await saveEdits()
    }
  }

  async function saveEdits() {
    setIsFinishing(true)
    try {
      await flush()
      if (onAutosave) await onAutosave(form)
      showToast?.('Edits saved.')
      onBack()
    } catch (failure) {
      showError(failure.message || 'Could not save the draft.')
    } finally {
      setIsFinishing(false)
    }
  }

  async function uploadInstead() {
    try {
      await flush()
      await onUpload()
    } catch (failure) {
      showError(failure.message || 'Could not save the draft before uploading.')
    }
  }

  async function submit(event) {
    event.preventDefault()
    if (!canSubmit || !onSubmit) return

    const submitError = formDSubmitError(form)
    if (submitError) {
      const warnings = ratingWarnings(form)
      const section = missingRatingSections(form)[0]
      const index = section
        ? warnings[section.id].findIndex((item) => item.rating || item.evidence)
        : -1
      setShowFieldWarnings(true)
      showError(submitError)
      if (section && index >= 0) {
        const warning = warnings[section.id][index]
        const fieldId = warning.evidence
          ? `review-criterion-${section.id}-${index}-evidence`
          : `review-criterion-${section.id}-${index}`

        document.getElementById(fieldId)?.scrollIntoView({
          behavior: 'smooth', block: 'center',
        })
      }
      return
    }

    setShowFieldWarnings(false)
    if (confirmSubmit) {
      setConfirmationError('')
      setIsConfirming(true)
      return
    }
    await submitForm()
  }

  async function submitForm() {
    setIsFinishing(true)
    setConfirmationError('')
    try {
      await flush()
      await onSubmit(form)
    } catch (failure) {
      const message = failure.message || 'Could not submit the form.'
      setConfirmationError(message)
      showError(message)
    } finally {
      setIsFinishing(false)
    }
  }

  function changeHeader(field, value) {
    setForm((current) => patchHeader(current, false, field, value))
  }

  return {
    form, setForm, notice, isError, saveError, isFinishing, showFieldWarnings,
    isConfirming, confirmationError, isBusy, flush, goBack, saveEdits,
    uploadInstead, submit, submitForm, changeHeader,
    closeConfirmation: () => setIsConfirming(false),
  }
}

export default useOnlineForm
