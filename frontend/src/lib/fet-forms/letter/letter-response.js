function emptyMine() {
  return {
    id: null,
    content: '',
    isSubmitted: false,
    attachments: [],
    updatedAt: null,
    authorName: '',
  }
}

function emptyPeople() {
  return { candidate: null, chair: null, dean: null }
}

function toLetterResponsesView(payload) {
  if (!payload) {
    return {
      sentAt: null,
      revisedAt: null,
      dueAt: null,
      isDueOverdue: false,
      isDuePassed: false,
      canWrite: false,
      packetLockReason: null,
      hasSubmitted: false,
      viewerKind: null,
      responses: [],
      mine: emptyMine(),
      previous: [],
      facultyName: '',
      department: '',
      reviewType: '',
      targetRank: '',
      people: emptyPeople(),
    }
  }

  return {
    sentAt: payload.sentAt ?? null,
    revisedAt: payload.revisedAt ?? null,
    dueAt: payload.dueAt ?? null,
    isDueOverdue: Boolean(payload.isDueOverdue),
    isDuePassed: Boolean(payload.isDuePassed),
    canWrite: Boolean(payload.canWrite),
    packetLockReason: payload.packetLockReason ?? null,
    hasSubmitted: Boolean(payload.hasSubmitted),
    viewerKind: payload.viewerKind ?? null,
    responses: payload.responses ?? [],
    mine: payload.mine ?? emptyMine(),
    previous: payload.previous ?? [],
    facultyName: payload.facultyName || '',
    department: payload.department || '',
    reviewType: payload.reviewType || '',
    targetRank: payload.targetRank || '',
    people: { ...emptyPeople(), ...payload.people },
  }
}

function otherResponses(responses, mineId) {
  return (responses ?? []).filter((item) => String(item.id) !== String(mineId || ''))
}

function letterResponseEditorKey(record) {
  return record.isSubmitted ? 'submitted' : 'draft'
}

function awaitingResponseCopy(packetLockReason) {
  if (packetLockReason === 'packet') {
    return 'Responses are closed because the FET packet has been submitted.'
  }

  if (packetLockReason === 'ended') {
    return 'Responses are closed because the review was ended early.'
  }

  return 'The evaluation team letter is not in yet. You can write a response after it is shared.'
}

function letterResponseFormCopy(variant, roleLabel = '', packetLockReason = null) {
  const isFaculty = variant === 'faculty'

  return {
    heading: roleLabel ? `${roleLabel} Response` : '',
    headingHint: 'Write your response to the letter, upload a file, or both.',
    savedTitle: 'Your response',
    editLabel: 'Edit response',
    attachLabel: 'Upload a file',
    submitLabel: 'Submit Response',
    showSaveDraft: true,
    awaitingPlaceholder: awaitingResponseCopy(packetLockReason),
    writePlaceholder: roleLabel && !isFaculty
      ? `Write your response as ${roleLabel}...`
      : 'Write your response to the evaluation team recommendation...',
    uploadTitle: 'Attach supporting file',
    uploadDescription: 'Any dossier file type is allowed.',
  }
}

function letterResponseFormState({ canWrite, record, isEditing, draft, isSubmitting = false }) {
  const isAwaiting = !canWrite
  const isSavedView = Boolean(!isEditing && (record.isSubmitted || record.id))
  const isSubmittedView = Boolean(isSavedView && record.isSubmitted)

  return {
    isAwaiting,
    isSavedView,
    isSubmittedView,
    isReadOnly: isAwaiting || isSavedView,
    canSubmit: !isSubmitting && Boolean(String(draft ?? '').trim() || (record.attachments ?? []).length > 0),
  }
}

// A submitted response stays on record while the author writes a new draft version of it.
function hasDraftOverSubmitted(responses) {
  return Boolean(responses?.hasSubmitted && responses?.mine?.id && !responses.mine.isSubmitted)
}

function previousResponseLabel(item, when) {
  const status = item.isSubmitted ? 'Submitted' : 'Draft saved'
  const reason = item.isEarlierLetter ? 'to the earlier letter' : 'replaced by a newer version'

  return `${status} ${when} · ${reason}`
}

function previousResponsesHint(items) {
  return (items ?? []).every((item) => item.isEarlierLetter)
    ? 'to the earlier version of the letter'
    : 'earlier versions'
}

// The server's overdue flag for whichever due date the response page shows: the one passed in,
// the responses' own due date, or the table row's.
function responseDueOverdue({ dueDate, isDueOverdue, responses, row }) {
  if (dueDate) {
    return Boolean(isDueOverdue)
  }

  if (responses?.dueAt) {
    return Boolean(responses.isDueOverdue)
  }

  return Boolean(row?.due && row?.isDueOverdue)
}

export {
  emptyMine,
  hasDraftOverSubmitted,
  letterResponseEditorKey,
  letterResponseFormCopy,
  letterResponseFormState,
  otherResponses,
  previousResponseLabel,
  previousResponsesHint,
  responseDueOverdue,
  toLetterResponsesView,
}
