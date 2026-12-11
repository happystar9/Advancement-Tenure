import ConfirmDialog from '../../confirm-dialog.jsx'
import FileDialog from '../../docs/file-dialog.jsx'
import { shareWarning } from '../../../lib/dossier/explorer/share-warning.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function DossierSubmitDialog({
  canSubmit,
  isFetReviewDue,
  needsAaReview = false,
  editDue = '',
  errorMessage,
  isSaving,
  onClose,
  onConfirm,
}) {
  const isBlocked = !canSubmit || !isFetReviewDue
  const title = needsAaReview ? 'Send to Academic Affairs' : 'Share with FET'

  if (isBlocked) {
    return (
      <FileDialog title={title} onClose={onClose}>
        <BlockedSubmit canSubmit={canSubmit} isFetReviewDue={isFetReviewDue} onClose={onClose} />
      </FileDialog>
    )
  }

  return (
    <ConfirmDialog
      title={title}
      message={shareWarning(editDue, needsAaReview)}
      confirmLabel={title}
      pendingLabel="Sending..."
      isPending={isSaving}
      showProgress
      errorMessage={errorMessage}
      onClose={onClose}
      onConfirm={onConfirm}
    />
  )
}

function BlockedSubmit({ canSubmit, isFetReviewDue, onClose }) {
  return (
    <div className="mt-4">
      {isFetReviewDue ? null : (
        <p className="text-sm text-red-700">
          Cannot send this dossier. You are not due for a FET review.
        </p>
      )}
      {canSubmit ? null : (
        <p className={`text-sm text-red-700 ${isFetReviewDue ? '' : 'mt-2'}`}>
          Cannot share this dossier. Not all required fields have files in them.
        </p>
      )}
      <div className="mt-4 flex justify-end">
        <button
          type="button"
          onClick={onClose}
          className={SECONDARY_BUTTON}
        >
          Close
        </button>
      </div>
    </div>
  )
}

export default DossierSubmitDialog
