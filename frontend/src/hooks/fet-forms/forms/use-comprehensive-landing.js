import { useState } from 'react'
import {
  decidedAcknowledgmentRows,
  rosterAcknowledgmentRows,
} from '../../../lib/fet-forms/forms/form-d-acknowledgment.js'

function landingRows(acknowledgments, record, roster) {
  if (acknowledgments.length) {
    return acknowledgments
  }

  if (record?.acknowledgments?.length) {
    return record.acknowledgments
  }

  return rosterAcknowledgmentRows(roster)
}

function unlockAffectedRows(rows) {
  return decidedAcknowledgmentRows(rows).filter((row) => row.role !== 'Lead')
}

function confirmationWork(confirmation, actions) {
  if (confirmation === 'unlock') {
    return actions.onReopenReview
  }
  if (confirmation === 'upload-new') {
    return actions.onUploadNew
  }

  if (confirmation === 'delete-file') {
    return actions.onDeleteFile
  }

  if (confirmation === 'switch-online') {
    return actions.onSwitchToOnline
  }

  return actions.onSubmitReview
}

function useComprehensiveLanding({
  record,
  canWrite,
  canSubmit,
  acknowledgments = [],
  roster = [],
  isPacketClosed,
  isLoading,
  isWorking = false,
  onDeleteFile,
  onSwitchToOnline,
  onStartOnline,
  onUploadNew,
  onReopenReview,
  onSubmitReview,
  onCreateNewOnline,
}) {
  const [confirmation, setConfirmation] = useState('')
  const [actionBusy, setActionBusy] = useState(false)
  const [actionError, setActionError] = useState('')
  const submitted = record?.status === 'submitted'
  const isFileRecord = record?.source === 'file'
  const rows = landingRows(acknowledgments, record, roster)
  const decidedRows = unlockAffectedRows(rows)
  const busy = isLoading || isWorking || actionBusy
  const editable = canWrite && !submitted && !isPacketClosed
  const canEditOnlineDraft = editable && !isFileRecord
  const canDeleteFile = Boolean(
    isFileRecord && onDeleteFile && !isPacketClosed && (editable || (canSubmit && submitted)),
  )
  const actionLabel = canEditOnlineDraft ? 'Edit draft' : submitted ? 'View review' : 'View draft'

  async function act(work) {
    setActionBusy(true)
    setActionError('')

    try {
      await work()
      setConfirmation('')
    } catch (failure) {
      setActionError(failure.message || 'Could not update the comprehensive review.')
    } finally {
      setActionBusy(false)
    }
  }

  function startOnline() {
    if (isFileRecord && onSwitchToOnline) {
      setConfirmation('switch-online')
      return
    }

    onStartOnline()
  }

  function ask(kind) {
    return () => setConfirmation(kind)
  }

  function unlockReview() {
    if (decidedRows.length === 0) {
      return act(onReopenReview)
    }

    setConfirmation('unlock')
  }

  function confirm() {
    return act(confirmationWork(confirmation, {
      onUploadNew, onDeleteFile, onSwitchToOnline, onSubmitReview, onReopenReview,
    }))
  }

  return {
    confirmation, actionBusy, actionError, submitted, isFileRecord, rows, decidedRows, busy,
    editable, canEditOnlineDraft, canDeleteFile, actionLabel, act, startOnline, ask, confirm,
    unlockReview,
    closeConfirmation: () => setConfirmation(''),
    onCreateOnline: confirmation === 'upload-new' && onCreateNewOnline
      ? () => act(onCreateNewOnline)
      : undefined,
  }
}

export default useComprehensiveLanding
