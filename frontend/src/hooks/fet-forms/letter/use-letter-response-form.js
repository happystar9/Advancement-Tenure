import { useState } from 'react'
import { requireUploadFile } from '../../../lib/upload/file-upload-options.js'
import useToast from '../../use-toast.js'
import useFormAutosave from '../forms/use-form-autosave.js'
import {
  emptyMine,
  letterResponseFormCopy,
  letterResponseFormState,
} from '../../../lib/fet-forms/letter/letter-response.js'

function hasStartedResponse(record) {
  return Boolean(String(record.content || '').trim() || (record.attachments ?? []).length > 0)
}

function useLetterResponseForm({
  variant = 'office',
  roleLabel = '',
  canWrite,
  packetLockReason = null,
  mine,
  onSaveDraft,
  onAutosave,
  onSubmit,
  onUploadFile,
  onRemoveFile,
}) {
  const record = mine ?? emptyMine()
  const [draft, setDraft] = useState(record.content || '')
  const [isEditing, setIsEditing] = useState(!record.isSubmitted && !hasStartedResponse(record))
  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const [isExpanded, setIsExpanded] = useState(hasStartedResponse(record))
  const [shouldFocus, setShouldFocus] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [isRemoving, setIsRemoving] = useState(false)
  const [isSavingDraft, setIsSavingDraft] = useState(false)
  const copy = letterResponseFormCopy(variant, roleLabel, packetLockReason)
  const state = letterResponseFormState({ canWrite, record, isEditing, draft, isSubmitting })
  const showToast = useToast()
  const isAutosaveOn = Boolean(onAutosave) && canWrite && isEditing && !record.isSubmitted
  const autosave = useFormAutosave(draft, onAutosave, isAutosaveOn, () => showToast?.('Draft saved.'))

  async function submit() {
    setIsSubmitting(true)

    try {
      await autosave.flush()
      await onSubmit(draft)
      setIsEditing(false)
    } finally {
      setIsSubmitting(false)
    }
  }

  async function saveDraft() {
    if (isSavingDraft) {
      return
    }

    setIsSavingDraft(true)

    try {
      await autosave.flush()
      await onSaveDraft(draft)
      setIsEditing(false)
    } catch {
      // The save error is already shown by the response hook.
    } finally {
      setIsSavingDraft(false)
    }
  }

  async function uploadAndRemovePrevious(file) {
    const previousFiles = record.attachments ?? []

    await autosave.flush()
    await onUploadFile(file)

    if (!onRemoveFile) {
      return
    }

    for (const previous of previousFiles) {
      await onRemoveFile(previous.docId)
    }
  }

  async function replaceFile(file) {
    setIsUploading(true)

    try {
      await uploadAndRemovePrevious(file)
    } finally {
      setIsUploading(false)
    }
  }

  async function addFile(payload) {
    await replaceFile(requireUploadFile(payload, 'Choose a file to attach.'))
  }

  async function removeFile(docId) {
    if (isRemoving) {
      return
    }

    setIsRemoving(true)

    try {
      await onRemoveFile(docId)
    } catch {
      // The remove error is already shown by the response hook.
    } finally {
      setIsRemoving(false)
    }
  }

  async function dropFiles(files) {
    setIsExpanded(true)

    if (files.length === 0 || isUploading) {
      return
    }

    try {
      await replaceFile(files[0])
    } catch {
      // The upload error is already shown by the response hook.
    }
  }

  function startEdit() {
    setIsEditing(true)
    setIsExpanded(true)
    setShouldFocus(true)
  }

  function expand() {
    setIsExpanded(true)
    setShouldFocus(true)
  }

  function openUpload() {
    setIsExpanded(true)
    setIsUploadOpen(true)
  }

  return {
    record,
    draft,
    setDraft,
    autosaveError: autosave.error,
    isUploadOpen,
    isExpanded,
    shouldFocus,
    copy,
    isSubmitting,
    isSavingDraft,
    isUploading,
    isRemoving,
    ...state,
    submit,
    saveDraft,
    addFile,
    dropFiles,
    removeFile: onRemoveFile ? removeFile : null,
    startEdit,
    expand,
    openUpload,
    closeUpload() {
      setIsUploadOpen(false)
    },
  }
}

export default useLetterResponseForm
