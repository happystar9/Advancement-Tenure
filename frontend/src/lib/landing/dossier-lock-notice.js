import { formatDate } from '../format-date.js'
import { AA_STATUS } from '../review-status.js'

const PENDING_NOTICE = 'Uploads are locked while Academic Affairs reviews your dossier.'
const APPROVED_NOTICE = 'Academic Affairs approved your dossier. Uploads are locked during this review.'

function returnedNotice(editDue) {
  const label = formatDate(editDue, { empty: '' })

  if (!label) {
    return 'Academic Affairs returned your dossier. Please make the changes and send it back.'
  }

  return `Academic Affairs returned your dossier. Please make the changes and send it back by ${label}.`
}

// The warning for the dossier tile while Academic Affairs holds, approved, or returned the dossier; empty otherwise.
function dossierLockNotice({ needsAaReview, aaStatus, editDue } = {}) {
  if (!needsAaReview) {
    return ''
  }

  if (aaStatus === AA_STATUS.pending) {
    return PENDING_NOTICE
  }

  if (aaStatus === AA_STATUS.approved) {
    return APPROVED_NOTICE
  }

  if (aaStatus === AA_STATUS.returned) {
    return returnedNotice(editDue)
  }

  return ''
}

export default dossierLockNotice
