import { formatDate } from '../../lib/format-date.js'
import FileDialog from '../docs/file-dialog.jsx'
import { ACCENT_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'

function SummaryRow({ label, children }) {
  return (
    <div className="grid grid-cols-[6rem_1fr] gap-2">
      <dt className="font-semibold text-gray-500">{label}</dt>
      <dd className="text-badger-800">{children}</dd>
    </div>
  )
}

function NewTeamSummary({ summary }) {
  return (
    <dl className="mt-4 grid gap-2 text-sm">
      <SummaryRow label="Faculty">{summary.facultyName}</SummaryRow>
      <SummaryRow label="Review">{summary.reviewLabel}</SummaryRow>
      <SummaryRow label="FET packet due">{formatDate(summary.dueDate)}</SummaryRow>
      <SummaryRow label="Lead">{summary.leadName}</SummaryRow>
      <SummaryRow label="Members">{summary.memberNames.join(', ')}</SummaryRow>
    </dl>
  )
}

function TeamChangeList({ changes }) {
  if (changes.length === 0) {
    return <p className="mt-4 text-sm text-gray-600">You have not changed anything on this team.</p>
  }

  return (
    <ul className="mt-4 grid gap-2 text-sm">
      {changes.map((change) => (
        <li key={change.id} className="grid grid-cols-[6rem_1fr] gap-2">
          <span className="font-semibold text-gray-500">{change.label}</span>
          <span className="text-badger-800">
            {change.from ? (
              <>
                <span className="text-gray-500 line-through">{change.from}</span>
                {' to '}
              </>
            ) : null}
            {change.to}
          </span>
        </li>
      ))}
    </ul>
  )
}

function FetAssignConfirmDialog({ isEditing, summary, changes, isSaving, onCancel, onConfirm }) {
  const hasNoChanges = isEditing && changes.length === 0

  return (
    <FileDialog
      title={isEditing ? 'Save changes to this team?' : 'Assign this team?'}
      onClose={onCancel}
      shouldCloseOnOutsideClick={false}
    >
      <p className="mt-2 text-sm text-gray-600">
        {isEditing
          ? `Review the changes to ${summary.facultyName}'s Faculty Evaluation Team.`
          : 'Check these details before assigning the team.'}
      </p>

      {isEditing ? <TeamChangeList changes={changes} /> : <NewTeamSummary summary={summary} />}
      {isEditing && changes.some((change) => change.id === 'removed') ? (
        <p className="mt-4 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-800">
          Removed members lose access to this review. Their submitted work stays and is marked as removed.
          Their unsubmitted drafts are deleted.
        </p>
      ) : null}

      <div className="mt-6 flex flex-wrap justify-end gap-3">
        <button
          type="button"
          disabled={isSaving || hasNoChanges}
          onClick={onConfirm}
          className={ACCENT_BUTTON}
        >
          {isEditing ? 'Save changes' : 'Assign team'}
        </button>
        <button type="button" onClick={onCancel} className={SECONDARY_BUTTON}>
          Cancel
        </button>
      </div>
    </FileDialog>
  )
}

export default FetAssignConfirmDialog
