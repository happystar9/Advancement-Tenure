import ConfirmDialog from '../confirm-dialog.jsx'

function choiceLabel(isRecommended) {
  return isRecommended ? 'Recommend' : 'Don’t recommend'
}

// Confirms the A&T committee's recommendation before the packet goes to the Provost and President.
function ForwardConfirmDialog({ isRecommended, packet, onClose, onSent }) {
  function confirm() {
    packet.send.mutate(isRecommended, {
      onSuccess: () => {
        onClose()
        onSent?.()
      },
    })
  }

  return (
    <ConfirmDialog
      title={`${choiceLabel(isRecommended)} and forward to the Provost?`}
      noticeLabel="Warning"
      notice={
        <>
          this records &ldquo;{choiceLabel(isRecommended)}&rdquo; as the A&amp;T committee&rsquo;s recommendation and
          sends the packet to the Provost and President. It cannot be undone. The A&amp;T letter locks and FET access ends.
        </>
      }
      tone={isRecommended ? 'success' : 'danger'}
      confirmLabel={`${choiceLabel(isRecommended)} and forward to Provost`}
      pendingLabel="Forwarding…"
      isPending={packet.send.isPending}
      showSpinner
      errorMessage={packet.send.isError ? packet.send.error.message : ''}
      onClose={onClose}
      onConfirm={confirm}
    />
  )
}

export default ForwardConfirmDialog
