import { useState } from 'react'
import { formatDate } from '../../../lib/format-date.js'
import useDocActions from '../../../hooks/docs/use-doc-actions.js'
import useRecommendationLetter from '../../../hooks/fet-forms/letter/use-recommendation-letter.js'
import useLetterResponses from '../../../hooks/fet-forms/letter/use-letter-responses.js'
import usePacket from '../../../hooks/fet-forms/letter/use-packet.js'
import { responsesAllowPacketSubmit } from '../../../lib/fet-forms/letter/packet-submit.js'
import ConfirmDialog from '../../confirm-dialog.jsx'
import InfoButton from '../../info-button.jsx'
import FetDetailCard from '../fet-detail-card.jsx'
import ReviseLetterButton from '../letter/revise-letter-button.jsx'
import PacketOfficeResponses from '../faculty-review/packet-office-responses.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'

function submitStatus({ packetReady, responsesReady, isLetterShared, dueAt }) {
  const lines = []

  if (!packetReady) {
    lines.push(
      'The packet needs a submitted comprehensive review that every FET member has agreed or disagreed with, at least one course observation, and a letter every FET member has agreed or disagreed with.',
    )
  }

  if (!isLetterShared) {
    lines.push('Share the letter with the candidate, chair, and dean before submitting the packet.')
  }

  if (isLetterShared && !responsesReady && dueAt) {
    lines.push(
      `Submit Packet to A&T stays unavailable until the candidate, chair, and dean respond to this letter, or until the day after ${formatDate(dueAt)}.`,
    )
  }

  if (isLetterShared && !responsesReady && !dueAt) {
    lines.push(
      'Submit Packet to A&T stays unavailable until this letter is shared and its response due date passes, or until all three responses are in.',
    )
  }

  return lines
}

function FinalSubmitTask({
  facultyName,
  reviewId,
  viewer,
  observationCount,
  hasComprehensive,
  allMembersAcknowledged = false,
  infoText = '',
}) {
  const { previewDoc } = useDocActions()
  const letter = useRecommendationLetter(reviewId, viewer)
  const responses = useLetterResponses(reviewId, viewer)
  const { isSubmitted, submit, isSaving, error, clearError } = usePacket(reviewId, viewer)
  const [isConfirmOpen, setIsConfirmOpen] = useState(false)
  const packetReady = (
    letter.hasLetter
    && letter.allMembersAcknowledged
    && observationCount > 0
    && hasComprehensive
    && allMembersAcknowledged
  )
  const isLetterShared = Boolean(responses.sentAt)
  const responsesReady = responsesAllowPacketSubmit(responses.responses, responses.isDuePassed, isLetterShared)
  const canSubmit = packetReady && responsesReady
  const canWrite = letter.canWrite
  const statusLines = submitStatus({ packetReady, responsesReady, isLetterShared, dueAt: responses.dueAt })

  function closeConfirm() {
    if (isSaving) {
      return
    }

    setIsConfirmOpen(false)
    clearError()
  }

  async function handleSubmit() {
    const isDone = await submit()

    if (isDone) {
      setIsConfirmOpen(false)
    }
  }

  return (
    <div className="grid gap-4">
      <FetDetailCard description={`Review responses and submit the packet for ${facultyName}.`}>
        <div className="grid gap-4 border-t border-badger-100 px-4 py-4">
          <p className="text-sm font-medium text-orange-800">
            {responses.dueAt
              ? `Responses due ${formatDate(responses.dueAt)}`
              : 'Responses are due 14 days after this letter is shared.'}
          </p>
          {responses.isLoading || letter.isLoading ? <p className="text-sm text-gray-500">Loading responses...</p> : null}
          {responses.hasError ? <p className="text-sm text-red-700">Could not load letter responses.</p> : null}
          {!responses.isLoading && !responses.hasError ? (
            <PacketOfficeResponses responses={responses.responses} people={responses.people} onViewFile={previewDoc} />
          ) : null}
          {isSubmitted ? (
            <p className="text-sm text-badger-800">This packet has been submitted to A&T.</p>
          ) : (
            <>
              {statusLines.map(function renderLine(line) {
                return (
                  <p key={line} className="mb-2 text-sm text-gray-500">{line}</p>
                )
              })}
              {canWrite ? (
                <div className="grid max-w-md gap-2">
                  <ReviseLetterButton letter={letter} />
                  <div className="flex items-center gap-2">
                    {infoText ? (
                      <InfoButton
                        label="About submitting the packet"
                        title="Submit Packet to A&T"
                        text={infoText}
                        panelClassName="w-64"
                        buttonClassName="border-badger-700 bg-badger-700 text-white hover:bg-badger-800"
                        opensRight
                      />
                    ) : null}
                    <button
                      type="button"
                      disabled={!canSubmit || isSaving || letter.isLoading || responses.isLoading}
                      onClick={() => setIsConfirmOpen(true)}
                      className={
                        canSubmit
                          ? PRIMARY_BUTTON
                          : 'cursor-not-allowed rounded-xl border border-badger-200 bg-white px-4 py-2 text-sm font-semibold text-gray-400'
                      }
                    >
                      {isSaving ? 'Submitting...' : 'Submit Packet to A&T'}
                    </button>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-500">The FET lead submits this packet.</p>
              )}
            </>
          )}
        </div>
      </FetDetailCard>
      {isConfirmOpen ? (
        <ConfirmDialog
          title="Submit Packet to A&T"
          message="Are you sure you want to submit this packet to A&T?"
          confirmLabel="Submit Packet to A&T"
          pendingLabel="Submitting..."
          isPending={isSaving}
          showProgress
          errorMessage={error}
          onClose={closeConfirm}
          onConfirm={handleSubmit}
        />
      ) : null}
    </div>
  )
}

export default FinalSubmitTask
