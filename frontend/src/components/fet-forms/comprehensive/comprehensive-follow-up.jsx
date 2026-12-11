import FileDialog from '../../docs/file-dialog.jsx'
import ProgressBar from '../../progress-bar.jsx'
import FormDAcknowledgments from '../acknowledgments/form-d-acknowledgments.jsx'
import AdditionalReviews from './additional-reviews.jsx'
import { ownAcknowledgmentStatus } from '../../../lib/fet-forms/shared/acknowledgment.js'
import { DANGER_BUTTON, PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'

function AcknowledgeAndDissent({
  submitted,
  busy,
  isPacketClosed,
  canWriteAdditional,
  record,
  additionalReviews,
  rows,
  allMembersAcknowledged,
  viewer,
  onSaveAcknowledgment,
  onStartAdditionalOnline,
  onStartAdditionalUpload,
  onViewAdditional,
  onViewFile,
  onDeleteAdditional,
}) {
  const hasDisagreed = ownAcknowledgmentStatus(rows, viewer) === 'disagreed'
  const showAcks = Boolean(rows.length)
  const showDissent = Boolean(additionalReviews.length || (hasDisagreed && canWriteAdditional))

  if (!showAcks && !showDissent) {
    return null
  }

  return (
    <>
      {showAcks ? (
        <div className="border-t border-badger-100 px-3 pb-3 pt-1">
          <FormDAcknowledgments
            heading="Agree or disagree"
            acknowledgments={rows}
            allMembersAcknowledged={allMembersAcknowledged}
            isSubmitted={submitted}
            viewer={viewer}
            onSave={onSaveAcknowledgment}
            isBusy={busy}
            isPacketClosed={isPacketClosed}
          />
        </div>
      ) : null}
      {showDissent ? (
        <div className="border-t border-badger-100 px-3 pb-3 pt-3">
          <h3 className="text-sm font-semibold text-badger-800">
            Dissenting review <span className="font-normal text-gray-500">(optional)</span>
          </h3>
          <p className="mt-2 text-xs leading-relaxed text-gray-500">
            Create or upload your own review if you disagree. The group Form D still stands.
          </p>
          <AdditionalReviews
            reviews={additionalReviews}
            viewer={viewer}
            canWrite={canWriteAdditional && Boolean(record) && !busy && hasDisagreed}
            isReady={submitted}
            isPacketClosed={isPacketClosed}
            onStartOnline={onStartAdditionalOnline}
            onStartUpload={onStartAdditionalUpload}
            onView={onViewAdditional}
            onViewFile={onViewFile}
            onDelete={onDeleteAdditional}
          />
        </div>
      ) : null}
    </>
  )
}

const CONFIRM_COPY = {
  submit: {
    title: 'Submit and lock comprehensive review?',
    body:
      'This submits and locks the group review and automatically records agreement for you as the FET lead. Other FET members must agree or disagree themselves. You can unlock the review later to make changes; members will need to agree or disagree again after you resubmit.',
    confirm: 'Submit and Lock Review',
    busy: 'Submitting...',
    danger: false,
    showProgress: true,
  },
  'upload-new': {
    title: 'Start a new comprehensive review?',
    body:
      'This reopens the review and clears all current agree or disagree responses. Upload a PDF or create a new online form. Other FET members must agree or disagree again after you submit.',
    confirm: 'Upload PDF',
    createOnline: 'Create new online form',
    busy: 'Opening...',
    danger: false,
  },
  unlock: {
    title: 'Unlock comprehensive review?',
    body: 'This reopens the review for editing and undoes these responses:',
    after:
      'The saved review is kept. Those members must agree or disagree again after you resubmit.',
    confirm: 'Unlock for editing',
    busy: 'Unlocking...',
    danger: false,
  },
  'delete-file': {
    title: 'Delete uploaded PDF?',
    body:
      'This removes the uploaded PDF. You can fill out the comprehensive review online or upload a different file. If the review was submitted, agree or disagree responses will be cleared.',
    confirm: 'Delete PDF',
    busy: 'Deleting...',
    danger: true,
  },
  'switch-online': {
    title: 'Replace uploaded PDF with an online form?',
    body:
      'This deletes the uploaded PDF so you can fill out the comprehensive review online. If the review was submitted, agree or disagree responses will be cleared.',
    confirm: 'Delete PDF and continue',
    busy: 'Deleting...',
    danger: true,
  },
}

function decisionWord(status) {
  return status === 'disagreed' ? 'disagreement' : 'agreement'
}

function unlockDecisionLine(row) {
  const name = row.name || 'FET member'
  const role = row.role ? ` (${row.role})` : ''

  return `${name}${role}: ${decisionWord(row.status)}`
}

function SubmitConfirmDialog({
  confirmation,
  actionBusy,
  actionError,
  decidedRows = [],
  onClose,
  onConfirm,
  onCreateOnline,
}) {
  const copy = CONFIRM_COPY[confirmation] || CONFIRM_COPY.submit
  const busyLabel = actionBusy ? copy.busy : copy.confirm
  const showDecidedRows = confirmation === 'unlock' && decidedRows.length > 0

  return (
    <FileDialog
      title={copy.title}
      onClose={() => {
        if (!actionBusy) onClose()
      }}
    >
      <p className="mt-4 text-sm leading-relaxed text-gray-600">{copy.body}</p>
      {showDecidedRows ? (
        <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-gray-700">
          {decidedRows.map((row) => (
            <li key={row.facultyId || row.name}>{unlockDecisionLine(row)}</li>
          ))}
        </ul>
      ) : null}
      {copy.after ? (
        <p className="mt-3 text-sm leading-relaxed text-gray-600">{copy.after}</p>
      ) : null}
      {actionError ? (
        <p role="alert" className="mt-3 text-sm text-red-700">
          {actionError}
        </p>
      ) : null}
      <div className="mt-5 flex flex-wrap justify-end gap-2">
        {onCreateOnline ? (
          <>
            <button type="button" disabled={actionBusy} onClick={onCreateOnline} className={PRIMARY_BUTTON}>
              {copy.createOnline}
            </button>
            <button type="button" disabled={actionBusy} onClick={onConfirm} className={SECONDARY_BUTTON}>
              {copy.confirm}
            </button>
          </>
        ) : (
          <button
            type="button"
            disabled={actionBusy}
            onClick={onConfirm}
            className={copy.danger ? DANGER_BUTTON : PRIMARY_BUTTON}
          >
            {busyLabel}
          </button>
        )}
        <button type="button" disabled={actionBusy} onClick={onClose} className={SECONDARY_BUTTON}>
          Cancel
        </button>
      </div>
      {copy.showProgress ? <ProgressBar isActive={actionBusy} label={copy.busy} className="mt-3" /> : null}
    </FileDialog>
  )
}

export { AcknowledgeAndDissent, SubmitConfirmDialog }
