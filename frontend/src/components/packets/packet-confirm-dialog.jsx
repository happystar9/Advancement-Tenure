import ConfirmDialog from '../confirm-dialog.jsx'
import ProgressBar from '../progress-bar.jsx'
import { PACKET_DECISIONS } from '../../lib/packets/packet-decisions.js'
import { recordingLabel, recordPercent } from '../../lib/packets/record-progress.js'

function choiceLabel(isRecommended) {
  return isRecommended ? 'Recommend' : 'Not recommend'
}

function dialogTitle(choice) {
  const count = choice.reviewIds.length

  return count === 1 ? `${choiceLabel(choice.isRecommended)}?` : `${choiceLabel(choice.isRecommended)} ${count} packets?`
}

function warningText(roleName, isRecommended) {
  if (roleName === 'provost' && !isRecommended) {
    return 'the President will then choose whether to recommend. You can switch back until the review is final.'
  }

  if (roleName === 'provost') {
    return 'the President goes back to Recommend by default unless they have already chosen.'
  }

  return PACKET_DECISIONS.president.confirmNotice
}

function failureText(result, total) {
  return `Could not record ${result.failedIds.length} of ${total} packets. Open each one to try again.`
}

function PacketConfirmDialog({ choice, roleName, recommendations, onRecorded, onClose }) {
  const result = recommendations.data
  const hasFailures = Boolean(result?.failedIds.length)
  const total = choice.reviewIds.length

  function confirm() {
    recommendations.mutate(choice, {
      onSuccess: (outcome) => {
        onRecorded()

        if (outcome.failedIds.length === 0) {
          onClose()
        }
      },
    })
  }

  return (
    <ConfirmDialog
      title={dialogTitle(choice)}
      notice={warningText(roleName, choice.isRecommended)}
      confirmLabel={`Record "${choiceLabel(choice.isRecommended)}"`}
      pendingLabel={recordingLabel(recommendations.doneCount, total)}
      cancelLabel={hasFailures ? 'Close' : 'Cancel'}
      isPending={recommendations.isPending}
      showSpinner
      isConfirmHidden={hasFailures}
      errorMessage={recommendations.isError ? recommendations.error.message : ''}
      onClose={onClose}
      onConfirm={confirm}>
      {hasFailures ? <p role="alert" className="text-sm text-red-700">{failureText(result, total)}</p> : null}
      {total > 1 ? (
        <ProgressBar
          isActive={recommendations.isPending}
          percent={recordPercent(recommendations.doneCount, total)}
          label="Recording packets"
          className="mt-4" />
      ) : null}
    </ConfirmDialog>
  )
}

export default PacketConfirmDialog
