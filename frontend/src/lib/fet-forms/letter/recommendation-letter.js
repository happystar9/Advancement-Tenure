import { formatDate } from '../../format-date.js'

function formatLetterDate(value) {
  return formatDate(value, { empty: '', invalid: '' })
}

function hasLetterRecord(record) {
  return Boolean(record?.docId)
}

function toLetterView(record) {
  const sentAt = record?.sentAt ?? null
  const sentTo = record?.sentTo ?? []
  const hasSent = Boolean(sentAt) || sentTo.length > 0
  const allFeedbackReceived = Boolean(record?.allFeedbackReceived)

  return {
    record,
    hasLetter: hasLetterRecord(record),
    agreements: record?.agreements ?? [],
    allMembersAcknowledged: Boolean(record?.allMembersAcknowledged),
    dissentLetters: record?.dissentLetters ?? [],
    isPacketClosed: Boolean(record?.isPacketClosed),
    sentAt,
    sentTo,
    hasSent,
    allFeedbackReceived,
    isAwaitingFeedback: hasSent && !allFeedbackReceived,
    uploadedAt: formatLetterDate(record?.uploadedAt),
    revisedAt: formatLetterDate(record?.revisedAt),
    isRevised: Boolean(record?.revisedAt),
    canWrite: Boolean(record?.canWriteLetter),
  }
}

function canChangeLetterFiles(letter) {
  return Boolean(letter) && !letter.isPacketClosed && !letter.isAwaitingFeedback
}

function requireLetterPdf(file) {
  const name = String(file?.name || '').toLowerCase()

  if (!name.endsWith('.pdf')) {
    throw new Error('Only PDF files are allowed.')
  }

  return file
}

export {
  canChangeLetterFiles,
  formatLetterDate,
  hasLetterRecord,
  requireLetterPdf,
  toLetterView,
}
