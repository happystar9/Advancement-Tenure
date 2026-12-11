import { useState } from 'react'
import { AA_STATUS } from '../../lib/review-status.js'
import { rememberDismissed, wasDismissed } from '../../lib/dossier/dismissed-notice.js'

function noticeKey(facultyId, decidedAt) {
  return `aa-returned-notice-${facultyId}-${decidedAt || ''}`
}

function useReturnedDossierNotice(facultyId, dossier) {
  const key = noticeKey(facultyId, dossier.aaDecidedAt)
  const [dismissedKey, setDismissedKey] = useState(null)
  const isReturned = !dossier.isLoading && dossier.aaStatus === AA_STATUS.returned
  const isOpen = isReturned && dismissedKey !== key && !wasDismissed(key)

  function dismiss() {
    rememberDismissed(key)
    setDismissedKey(key)
  }

  return { isOpen, dismiss }
}

export default useReturnedDossierNotice
