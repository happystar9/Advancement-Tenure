const SHARE_RECIPIENTS = [
  { id: 'candidate', label: 'Candidate' },
  { id: 'department_chair', label: 'Department Chair' },
  { id: 'dean', label: 'Dean' },
]

const COMPREHENSIVE_PENDING_NOTICE =
  'Submit the comprehensive review and have every member agree or disagree with it before the letter can be sent.'

function shareRecipientLabels(ids) {
  const selected = new Set(ids ?? [])

  return SHARE_RECIPIENTS.filter((row) => selected.has(row.id)).map((row) => row.label)
}

function isComprehensiveReadyForLetter(record) {
  return record?.status === 'submitted' && Boolean(record.allMembersAcknowledged)
}

export {
  COMPREHENSIVE_PENDING_NOTICE,
  SHARE_RECIPIENTS,
  isComprehensiveReadyForLetter,
  shareRecipientLabels,
}
