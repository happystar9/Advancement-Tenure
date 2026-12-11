import { useState } from 'react'
import usePacketDecision from '../../hooks/packets/use-packet-decision.js'
import ConfirmDialog from '../confirm-dialog.jsx'
import { CHOICE_LABELS, PACKET_DECISIONS } from '../../lib/packets/packet-decisions.js'
import { DANGER_BUTTON, SUCCESS_BUTTON } from '../button-styles.js'

function ConfirmDecision({ isAgreed, label, notice, decision, onClose }) {
  function confirm() {
    decision.mutate(isAgreed, { onSuccess: onClose })
  }

  return (
    <ConfirmDialog
      title={`${label}?`}
      notice={notice}
      tone={isAgreed ? 'success' : 'danger'}
      confirmLabel={`Record "${label}"`}
      pendingLabel="Recording…"
      isPending={decision.isPending}
      showSpinner
      errorMessage={decision.isError ? decision.error.message : ''}
      onClose={onClose}
      onConfirm={confirm}
    />
  )
}

// Shows the standing choice and offers only the switch to the other one.
function PacketDecisionActions({ row, reviewId, viewer, roleName }) {
  const config = PACKET_DECISIONS[roleName]
  const decision = usePacketDecision(roleName, reviewId, viewer)
  const [pendingChoice, setPendingChoice] = useState(null)
  const choice = config.currentChoice(row)
  const isRecommended = choice === 'default' || choice === 'recommended'
  const isDisabled = !config.canRecord(row) || decision.isPending

  return (
    <section className="rounded-2xl border border-badger-100 bg-white px-5 py-5 shadow-sm">
      <h2 className="text-lg font-semibold text-badger-800">{config.heading}</h2>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          {choice ? <p className="text-sm font-semibold text-badger-800">{CHOICE_LABELS[choice]}</p> : null}
          <p className="text-sm text-gray-500">{config.waitingCopy(row)}</p>
        </div>
        {row.hasFinalDecision ? null : (
          <div className="flex flex-wrap gap-2">
            {isRecommended ? null : (
              <button type="button" disabled={isDisabled} onClick={() => setPendingChoice(true)} className={SUCCESS_BUTTON}>
                {config.agreeLabel}
              </button>
            )}
            {choice === 'not-recommended' ? null : (
              <button type="button" disabled={isDisabled} onClick={() => setPendingChoice(false)} className={DANGER_BUTTON}>
                {config.disagreeLabel}
              </button>
            )}
          </div>
        )}
      </div>
      {pendingChoice !== null ? (
        <ConfirmDecision isAgreed={pendingChoice} label={pendingChoice ? config.agreeLabel : config.disagreeLabel}
          notice={config.confirmNotice} decision={decision} onClose={() => setPendingChoice(null)} />
      ) : null}
    </section>
  )
}

export default PacketDecisionActions
