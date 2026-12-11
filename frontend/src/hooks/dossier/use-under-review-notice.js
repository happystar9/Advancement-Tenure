import { useState } from 'react'
import useSwitchRole from '../login/use-switch-role.js'
import useToast from '../use-toast.js'
import useDossier from './use-dossier.js'
import { rememberDismissed, wasDismissed } from '../../lib/dossier/dismissed-notice.js'

const DASHBOARD_ROLE = 'faculty_member'
const DASHBOARD_PATH = '/facultylandingpage'

function noticeKey(facultyId) {
  return `under-review-notice-${facultyId}`
}

// A chair or dean whose own review is open: a dialog once per session, then a banner, both linking to their dashboard.
function useUnderReviewNotice(facultyId) {
  const dossier = useDossier(facultyId)
  const switchRole = useSwitchRole()
  const showToast = useToast()
  const key = noticeKey(facultyId)
  const [isDismissedNow, setIsDismissedNow] = useState(false)
  const isUnderReview = !dossier.isLoading && (dossier.hasFet || dossier.isFetReviewDue)
  const isDialogOpen = isUnderReview && !isDismissedNow && !wasDismissed(key)

  function dismiss() {
    rememberDismissed(key)
    setIsDismissedNow(true)
  }

  async function goToDashboard() {
    dismiss()

    try {
      await switchRole(DASHBOARD_ROLE, DASHBOARD_PATH, { reviewId: null, dossierId: null })
    } catch (error) {
      showToast(error?.message || 'Could not open your dashboard', 'error')
    }
  }

  return { isUnderReview, isDialogOpen, dismiss, goToDashboard }
}

export default useUnderReviewNotice
