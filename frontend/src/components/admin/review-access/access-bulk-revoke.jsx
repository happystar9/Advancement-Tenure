import { useState } from 'react'
import useToast from '../../../hooks/use-toast.js'
import ConfirmDialog from '../../confirm-dialog.jsx'
import { SMALL_DANGER_BUTTON } from '../../button-styles.js'

function resultText(result) {
  const ended = `Ended access for ${result.memberCount} FET members on ${result.reviewCount} reviews.`

  if (!result.failedReviewIds?.length) {
    return ended
  }

  return `${ended} ${result.failedReviewIds.length} reviews could not be changed; try them again.`
}

function AccessBulkRevoke({ selection, revokeMany }) {
  const [isConfirming, setIsConfirming] = useState(false)
  const showToast = useToast()
  const count = selection.selectedVisible.length

  function confirmRevoke() {
    revokeMany.mutate(
      { reviewIds: selection.selectedVisible },
      {
        onSuccess: (result) => {
          setIsConfirming(false)
          selection.clear()
          showToast(resultText(result), result.failedReviewIds?.length ? 'error' : undefined)
        },
        onError: (error) => showToast(error.message, 'error'),
      },
    )
  }

  return (
    <>
      <button type="button" disabled={count === 0} onClick={() => setIsConfirming(true)} className={SMALL_DANGER_BUTTON}>
        Revoke access for selected ({count})
      </button>

      {isConfirming ? (
        <ConfirmDialog
          title={`Revoke access for ${count} reviews?`}
          message={`End dossier access for every FET member on ${count} selected reviews? They lose access in the app right away, and SharePoint follows within a few minutes. You can grant access again from each review.`}
          confirmLabel={`Revoke ${count}`}
          pendingLabel="Revoking..."
          tone="danger"
          isPending={revokeMany.isPending}
          showProgress
          onClose={() => setIsConfirming(false)}
          onConfirm={confirmRevoke}
        />
      ) : null}
    </>
  )
}

export default AccessBulkRevoke
