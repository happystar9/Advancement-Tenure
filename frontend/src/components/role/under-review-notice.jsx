import useUnderReviewNotice from '../../hooks/dossier/use-under-review-notice.js'
import { SECONDARY_BUTTON } from '../button-styles.js'
import ConfirmDialog from '../confirm-dialog.jsx'

const NOTICE_TEXT = 'You have an open review of your own. Your dossier, deadlines, and FET letter are on your faculty dashboard.'

function UnderReviewNotice({ facultyId }) {
  const notice = useUnderReviewNotice(facultyId)

  if (!notice.isUnderReview) {
    return null
  }

  return (
    <>
      <div
        role="status"
        className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-amber-50 px-4 py-3 ring-1 ring-amber-200"
      >
        <div className="grid gap-0.5">
          <p className="text-sm font-semibold text-amber-900">You are under review</p>
          <p className="text-sm text-amber-800">{NOTICE_TEXT}</p>
        </div>
        <button type="button" onClick={notice.goToDashboard} className={SECONDARY_BUTTON}>
          Go to my dashboard
        </button>
      </div>

      {notice.isDialogOpen ? (
        <ConfirmDialog
          title="You are under review"
          message={NOTICE_TEXT}
          confirmLabel="Go to my dashboard"
          cancelLabel="Stay here"
          onClose={notice.dismiss}
          onConfirm={notice.goToDashboard}
        />
      ) : null}
    </>
  )
}

export default UnderReviewNotice
