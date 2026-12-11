import { AA_STATUS } from '../review-status.js'

const AA_STATUS_LABELS = {
  [AA_STATUS.pending]: 'Submitted',
  [AA_STATUS.approved]: 'Approved',
  [AA_STATUS.returned]: 'Returned',
}

function dossierStatus(row) {
  const label = AA_STATUS_LABELS[row.aaStatus]

  if (label) {
    return label
  }

  return row.dossierSubmittedAt ? 'Submitted' : 'Not submitted'
}

export default dossierStatus
