import { useEffect, useState } from 'react'
import { useSubmitNotice } from './use-submit-notice.js'
import useFormAutosave from './use-form-autosave.js'
import { formCFieldWarnings, formCMissingFields, formCSubmitError, normalizeFormCPayload } from '../../../lib/fet-forms/forms/form-c-payload.js'
import useToast from '../../use-toast.js'
import { FORM_CONTENT } from '../../../lib/fet-forms/shared/form-data.js'

function scrollToField(id) {
  if (!id) {
    return
  }

  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
}

function useFormCShell({
  formType,
  content,
  facultyName,
  payload,
  isReadOnly,
  isSaving,
  onBack,
  onCancel,
  onAutosave,
  onSubmit,
  onModalityChange,
  onRegisterFlush,
}) {
  const { notice, isError, showNotice, showError, clearNotice } = useSubmitNotice()
  const showToast = useToast()
  const [form, setForm] = useState(() =>
    normalizeFormCPayload(payload, { facultyName, formType }),
  )
  const [showFieldWarnings, setShowFieldWarnings] = useState(false)
  const [isChangingModality, setIsChangingModality] = useState(false)
  const { error: saveError, flush, cancelPending } = useFormAutosave(
    form,
    onAutosave,
    Boolean(onAutosave) && !isReadOnly,
    () => showToast?.('Changes saved'),
  )

  useEffect(() => {
    onRegisterFlush?.(flush)
  }, [flush, onRegisterFlush])

  const isBusy = isSaving || isChangingModality
  const showModality = Boolean(onModalityChange) && !isReadOnly
  const fieldWarnings = showFieldWarnings ? formCFieldWarnings(form) : null
  const missingFields = isReadOnly ? [] : formCMissingFields(form, content.criteria)

  async function goBack() {
    await flush()
    onBack()
  }

  async function changeModality(nextType) {
    if (nextType === formType) {
      return
    }

    setIsChangingModality(true)

    try {
      await flush()
      await onModalityChange(nextType)
    } catch (failure) {
      showError(failure.message || 'Could not change teaching modality.')
      setIsChangingModality(false)
    }
  }

  async function cancel() {
    try {
      await cancelPending()
      await onCancel()
    } catch (failure) {
      showError(failure.message || 'Could not cancel the observation.')
    }
  }

  async function submit(event) {
    event.preventDefault()

    const submitError = formCSubmitError(form)

    if (submitError) {
      clearNotice()
      setShowFieldWarnings(true)
      scrollToField(missingFields[0]?.id)
      return
    }

    setShowFieldWarnings(false)

    try {
      await flush()
      await onSubmit({ ...form, formType })
      showNotice(`${FORM_CONTENT.observation.title} submitted.`)
    } catch (submitFailure) {
      showError(submitFailure.message || 'Could not submit the form.')
    }
  }

  return {
    form, setForm, notice, isError, saveError, flush, isBusy, showModality,
    fieldWarnings, missingFields, goBack, changeModality, cancel, submit,
  }
}

export { scrollToField }

export default useFormCShell
