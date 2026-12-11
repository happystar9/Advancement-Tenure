import { useState } from 'react'
import useEndReviewEarly from '../../hooks/admin/use-end-review-early.js'
import useToast from '../../hooks/use-toast.js'
import ConfirmDialog from '../confirm-dialog.jsx'

const REASON_LIMIT = 1000

function EndReviewEarlyDialog({ row, viewer, onClose }) {
  const [reason, setReason] = useState('')
  const endEarly = useEndReviewEarly(viewer)
  const showToast = useToast()

  function confirm() {
    endEarly.mutate(
      { reviewId: row.id, reason: reason.trim() },
      {
        onSuccess: (result) => {
          showToast?.(result?.accessWarning || `Ended ${row.name}'s review early`, result?.accessWarning ? 'error' : 'success')
          onClose()
        },
      },
    )
  }

  return (
    <ConfirmDialog
      title="End review early?"
      description={row.name}
      tone="danger"
      confirmLabel="End review early"
      pendingLabel="Ending..."
      isPending={endEarly.isPending}
      errorMessage={endEarly.error?.message || ''}
      onClose={onClose}
      onConfirm={confirm}
    >
      <div className="grid gap-2 text-sm text-gray-700">
        <p>This stops the review where it is and moves it to Past FET teams. It cannot be undone.</p>
        <p>The FET loses access to the review, no more steps can be completed, and the work done so far is kept.</p>
        <p>{row.name} will see this review as &quot;Ended early by admin&quot;. They will not see the reason.</p>
      </div>
      <label className="mt-4 block text-sm font-semibold text-badger-800">
        Reason <span className="font-normal text-gray-500">(optional, only admins can see it)</span>
        <textarea
          rows="3"
          maxLength={REASON_LIMIT}
          value={reason}
          onChange={(event) => setReason(event.target.value)}
          className="mt-1 block w-full resize-y rounded-lg border border-badger-200 bg-white px-3 py-2 text-sm font-normal text-badger-800 outline-none focus:border-badger-500"
        />
      </label>
    </ConfirmDialog>
  )
}

export default EndReviewEarlyDialog
