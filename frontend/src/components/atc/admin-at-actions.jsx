import { useState } from 'react'
import useAtPacket from '../../hooks/atc/use-at-packet.js'
import { atRecommendationLabel, canForwardToProvost } from '../../lib/table/at-recommendation-label.js'
import ForwardConfirmDialog from './forward-confirm-dialog.jsx'
import { DANGER_BUTTON, SUCCESS_BUTTON } from '../button-styles.js'

function statusCopy(row, hasSend) {
  if (!row.isFetForward) return 'The FET has not sent this packet to A&T yet.'
  if (row.isAtForward) return 'Sent to the Provost and President.'
  if (!row.isLetterComplete) return 'The FET letter must be complete and approved by every FET member first.'
  if (!hasSend) return 'Ready to record from Forward to Provost.'

  return 'After the A&T committee meets, record its recommendation. This sends the packet to the Provost.'
}

// hasSend is off in the packet card; sending happens from the Forward to Provost view.
function AdminAtActions({ row, reviewId, viewer, hasSend = true, onDone }) {
  const packet = useAtPacket(reviewId, viewer)
  const [pendingChoice, setPendingChoice] = useState(null)
  const recorded = atRecommendationLabel(row)
  const canSend = hasSend && canForwardToProvost(row)

  return (
    <div className="mt-4 border-t border-badger-100 pt-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-badger-800">A&amp;T recommendation: {recorded || 'Not recorded'}</p>
          <p className="mt-1 text-xs text-gray-500">{statusCopy(row, hasSend)}</p>
        </div>
        {canSend ? (
          <div className="ml-auto flex flex-wrap justify-end gap-2">
            <button type="button" disabled={packet.isBusy} onClick={() => setPendingChoice(true)} className={SUCCESS_BUTTON}>
              Recommend and forward to Provost
            </button>
            <button type="button" disabled={packet.isBusy} onClick={() => setPendingChoice(false)} className={DANGER_BUTTON}>
              Don&rsquo;t recommend and forward to Provost
            </button>
          </div>
        ) : null}
      </div>
      {pendingChoice !== null ? (
        <ForwardConfirmDialog isRecommended={pendingChoice} packet={packet} onClose={() => setPendingChoice(null)}
          onSent={onDone} />
      ) : null}
    </div>
  )
}

export default AdminAtActions
