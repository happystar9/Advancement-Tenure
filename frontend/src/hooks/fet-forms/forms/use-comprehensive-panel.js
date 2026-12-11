import { useState } from 'react'
import useToast from '../../use-toast.js'
import { viewerFacultyId } from '../../../lib/fet-forms/forms/form-d-acknowledgment.js'
import runPanelWork from '../../../lib/fet-forms/forms/run-panel-work.js'
import useAdditionalReviewActions from './use-additional-review-actions.js'
import usePanelNavigation from './use-panel-navigation.js'
import useReviewFileActions from './use-review-file-actions.js'

function ownAdditional(reviews, viewer) {
  const viewerId = viewerFacultyId(viewer)

  return (reviews ?? []).find((row) => String(row.ownerFacultyId) === viewerId) || null
}

function isAdditionalReadOnly({ isFet, record, additionalRecord, viewer }) {
  return (isFet && record?.status !== 'submitted') || Boolean(
    additionalRecord &&
      (additionalRecord.status === 'submitted' ||
        String(additionalRecord.ownerFacultyId) !== viewerFacultyId(viewer)),
  )
}

function useComprehensivePanel({
  isFet = true,
  canWrite,
  canSubmit,
  record,
  additionalReviews,
  viewer,
  onSave,
  onSubmit,
  onReopen,
  onSubmitFile,
  onUploadFile,
  onSaveAdditional,
  onSubmitAdditional,
  onSubmitAdditionalFile,
  onUploadAdditionalFile,
  onDeleteAdditional,
  onDeleteFile,
}) {
  const navigation = usePanelNavigation({ isFet, canWrite, record })
  const { entryMode, uploadMode, actionError, setActionError, back, openMode } = navigation
  const [isWorking, setIsWorking] = useState(false)
  const showToast = useToast()
  const isReadOnly = entryMode === 'preview' || record?.status === 'submitted' || !canWrite
  const maySubmit = canSubmit ?? canWrite
  const mine = ownAdditional(additionalReviews, viewer)
  const additionalRecord = navigation.activeAdditional || mine
  const additionalReadOnly = isAdditionalReadOnly({ isFet, record, additionalRecord, viewer })

  function runWork(options) {
    return runPanelWork({ setIsWorking, setActionError, back, ...options })
  }

  async function submit(payload) {
    await runWork({
      work: () => onSubmit(payload),
      errorFallback: 'Could not submit the review.',
    })
    showToast?.('Review submitted.')
    back()
  }

  async function submitDraft() {
    try {
      await submit()
    } catch (failure) {
      if (isFet) throw failure
      setActionError(failure.message || 'Could not submit the review.')
    }
  }

  async function reopen(options = {}) {
    await runWork({
      work: onReopen,
      errorFallback: 'Could not reopen the review.',
    })

    if (options.silent) {
      return
    }

    showToast?.(
      'Review reopened. Resubmitting records agreement for the lead; other members must agree or disagree again.',
    )

    if (record?.source !== 'file') {
      openMode('online')
    }
  }

  const fileActions = useReviewFileActions({
    isFet,
    maySubmit,
    record,
    runWork,
    reopen,
    openMode,
    setEntryMode: navigation.setEntryMode,
    setUploadMode: navigation.setUploadMode,
    onSubmitFile,
    onUploadFile,
    onDeleteFile,
  })
  const additionalActions = useAdditionalReviewActions({
    runWork,
    back,
    setEntryMode: navigation.setEntryMode,
    setUploadMode: navigation.setUploadMode,
    setActionError,
    onSubmitAdditional,
    onSubmitAdditionalFile,
    onUploadAdditionalFile,
    onDeleteAdditional,
  })

  return {
    entryMode,
    uploadMode,
    isWorking,
    actionError,
    isReadOnly,
    maySubmit,
    mine,
    additionalRecord,
    additionalReadOnly,
    back,
    openMode,
    autosave: onSave,
    submit,
    submitDraft,
    reopen,
    ...fileActions,
    autosaveAdditional: onSaveAdditional,
    ...additionalActions,
    closeUpload: navigation.closeUpload,
  }
}

export default useComprehensivePanel
