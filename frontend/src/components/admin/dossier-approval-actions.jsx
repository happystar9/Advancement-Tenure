import { useState } from 'react'
import useDossierApproval from '../../hooks/admin/use-dossier-approval.js'
import { needsAaReview } from '../../lib/admin/aa-upload/aa-review-status.js'
import DueDateForm from './due-dates/due-date-form.jsx'
import { currentDossierDue, todayIso } from '../../lib/admin/due-dates/due-date-text.js'
import ReturnMessageList from '../dossier/walk/return-message-list.jsx'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'
import Spinner from '../spinner.jsx'
import { AA_STATUS } from '../../lib/review-status.js'

const SPINNER_BUTTON = 'inline-flex items-center gap-2'

const FIELD_CLASS =
  'rounded-lg border border-badger-200 px-3 py-2 text-sm text-gray-800 focus:border-badger-500 focus:outline-none'

const RETURN_NOTE_LIMIT = 4000

const STATUS_COPY = {
  [AA_STATUS.pending]: 'waiting for your completeness review. The FET cannot see it yet.',
  [AA_STATUS.approved]: 'approved and shared with the FET.',
  [AA_STATUS.returned]: 'returned to the faculty member to finish and send back.',
}

const NO_FET_STATUS_COPY = {
  ...STATUS_COPY,
  [AA_STATUS.approved]: 'approved. It will be shared with the FET once one is created.',
}

function NoFetNotice() {
  return (
    <div role="status" className="rounded-xl border border-orange-300 bg-orange-50 px-4 py-3">
      <p className="text-sm font-semibold text-orange-800">No FET assigned</p>
      <p className="text-sm text-orange-700">
        You can approve this dossier now. It stays in this list until a FET is created, and the FET can see it then.
      </p>
    </div>
  )
}

function counterClass(length) {
  if (length >= RETURN_NOTE_LIMIT) {
    return 'text-red-700'
  }

  return length >= RETURN_NOTE_LIMIT * 0.9 ? 'text-orange-700' : 'text-gray-500'
}

function ReturnForm({ isBusy, isReturning, onCancel, onSubmit }) {
  const [note, setNote] = useState('')
  const [dueExtendedTo, setDueExtendedTo] = useState('')
  const hasNote = note.trim().length > 0

  function submit(event) {
    event.preventDefault()
    onSubmit({ note: note.trim(), dueExtendedTo })
  }

  return (
    <form onSubmit={submit} className="mt-4 grid gap-3 rounded-xl border border-badger-100 bg-badger-50/60 p-4">
      <label className="text-sm font-medium text-badger-800">
        What is missing or incomplete?
        <textarea
          value={note}
          onChange={(event) => setNote(event.target.value)}
          rows={3}
          maxLength={RETURN_NOTE_LIMIT}
          aria-describedby="return-note-count"
          className={`mt-1 block w-full ${FIELD_CLASS}`}
        />
        <span id="return-note-count" className={`mt-1 block text-right text-xs font-normal ${counterClass(note.length)}`}>
          {note.length.toLocaleString()} / {RETURN_NOTE_LIMIT.toLocaleString()} characters
        </span>
      </label>
      <label className="text-sm font-medium text-badger-800">
        New due date (optional)
        <span className="block text-xs font-normal text-gray-500">
          If left blank and the due date is less than a week away, it moves to one week from today.
        </span>
        <input type="date" min={todayIso()} value={dueExtendedTo}
          onChange={(event) => setDueExtendedTo(event.target.value)} className={`mt-1 block ${FIELD_CLASS}`} />
      </label>
      <div className="flex justify-end gap-2">
        <button type="submit" disabled={isBusy || !hasNote} className={`${SPINNER_BUTTON} ${PRIMARY_BUTTON}`}>
          <Spinner isActive={isReturning} />
          {isReturning ? 'Returning...' : 'Return to faculty'}
        </button>
        <button type="button" onClick={onCancel} disabled={isBusy} className={SECONDARY_BUTTON}>Cancel</button>
      </div>
    </form>
  )
}

function approveLabel(isApproving, isMissingFet) {
  if (isApproving) {
    return 'Approving...'
  }

  return isMissingFet ? 'Approve' : 'Approve and send to FET'
}

function DossierApprovalActions({ row, viewer, onDone, notice = null, extraActions = null }) {
  const approval = useDossierApproval(row.facultyId ?? row.id, viewer)
  const [openForm, setOpenForm] = useState('')
  const status = row.aaStatus || ''
  const isMissingFet = row.hasFetTeam === false
  const statusCopy = isMissingFet ? NO_FET_STATUS_COPY : STATUS_COPY

  if (!needsAaReview(row)) {
    return null
  }

  function closeForm() {
    setOpenForm('')
  }

  return (
    <div className="grid gap-2">
      {notice}
      {isMissingFet && status !== AA_STATUS.returned ? <NoFetNotice /> : null}
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2">
        <p className="text-sm text-gray-700">
          <span className="font-medium text-badger-800">Dossier is </span>
          {statusCopy[status] || 'not sent to Academic Affairs yet.'}
        </p>
        <div className="flex flex-wrap items-center gap-2">
          {status === AA_STATUS.pending ? (
            <>
              <button type="button" disabled={approval.isBusy} onClick={() => approval.approve.mutate(undefined, { onSuccess: onDone })} className={`${SPINNER_BUTTON} ${PRIMARY_BUTTON}`}>
                <Spinner isActive={approval.approve.isPending} />
                {approveLabel(approval.approve.isPending, isMissingFet)}
              </button>
              <button type="button" disabled={approval.isBusy} onClick={() => setOpenForm('return')} className={SECONDARY_BUTTON}>
                Return to faculty
              </button>
            </>
          ) : null}
          {status === AA_STATUS.approved ? (
            <button type="button" disabled={approval.isBusy} onClick={() => approval.undo.mutate()} className={`${SPINNER_BUTTON} ${SECONDARY_BUTTON}`}>
              <Spinner isActive={approval.undo.isPending} />
              {approval.undo.isPending ? 'Undoing...' : 'Undo approval'}
            </button>
          ) : null}
          <button type="button" disabled={approval.isBusy} onClick={() => setOpenForm('due')} className={SECONDARY_BUTTON}>
            Change Dossier due date
          </button>
          {extraActions}
        </div>
      </div>
      {row.aaReturnNotes?.length ? (
        <div>
          <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-gray-500">
            Messages sent to faculty ({row.aaReturnNotes.length})
          </p>
          <ReturnMessageList messages={row.aaReturnNotes} />
        </div>
      ) : null}
      {openForm === 'return' ? (
        <ReturnForm isBusy={approval.isBusy} isReturning={approval.sendBack.isPending} onCancel={closeForm}
          onSubmit={(payload) => approval.sendBack.mutate(payload, { onSuccess: onDone ?? closeForm })} />
      ) : null}
      {openForm === 'due' ? (
        <DueDateForm label="dossier" due={currentDossierDue(row)} isExtended={Boolean(row.dueExtendedTo)}
          isBusy={approval.isBusy} onCancel={closeForm}
          onSave={(value) => approval.extend.mutate(value, { onSuccess: closeForm })}
          note="Extending the date reopens a past-due dossier for editing." />
      ) : null}
      {approval.error ? <p role="alert" className="text-sm text-red-700">{approval.error.message}</p> : null}
    </div>
  )
}

export default DossierApprovalActions
