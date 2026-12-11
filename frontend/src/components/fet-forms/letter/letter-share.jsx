import { useRef, useState } from 'react'
import { shareRecipientLabels } from '../../../lib/fet-forms/letter/letter-share.js'
import { formatLetterDate } from '../../../lib/fet-forms/letter/recommendation-letter.js'
import { PRIMARY_BUTTON } from '../../button-styles.js'
import Spinner from '../../spinner.jsx'

function shareLabel(isSending, hasDissent) {
  if (isSending) {
    return 'Sharing...'
  }

  return hasDissent
    ? 'Share letters with candidate, chair, and dean'
    : 'Share letter with candidate, chair, and dean'
}

function LetterShare({
  canSend,
  sentAt,
  sentTo = [],
  actionError,
  onSend,
  hasDissent = false,
}) {
  const hasSent = Boolean(sentAt) || sentTo.length > 0
  const [isSending, setIsSending] = useState(false)
  const isSendingRef = useRef(false)

  async function handleSend() {
    if (isSendingRef.current) {
      return
    }

    isSendingRef.current = true
    setIsSending(true)

    try {
      await onSend()
    } catch {
      // The send error is shown through actionError.
    } finally {
      isSendingRef.current = false
      setIsSending(false)
    }
  }

  if (!canSend) {
    return null
  }

  return (
    <div className="mt-3">
      {actionError ? (
        <p role="status" className="mb-3 text-sm text-red-700">
          {actionError}
        </p>
      ) : null}
      {hasSent ? (
        <p className="text-sm text-green-700">
          Sent to {shareRecipientLabels(sentTo).join(', ') || 'the candidate, chair, and dean'}
          {sentAt ? ` on ${formatLetterDate(sentAt)}` : ''}.
        </p>
      ) : (
        <button
          type="button"
          onClick={handleSend}
          disabled={isSending}
          className={`${PRIMARY_BUTTON} inline-flex w-fit items-center gap-2`}>
          <Spinner isActive={isSending} />
          {shareLabel(isSending, hasDissent)}
        </button>
      )}
    </div>
  )
}

export default LetterShare
