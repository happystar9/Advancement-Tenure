import Pill from '../../pill.jsx'
import { PRIMARY_BUTTON, SECONDARY_BUTTON, formatDate } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'

const ACTIONS = {
  departed: [
    { choice: 'mark_left', label: 'Mark as left', isPrimary: true },
    { choice: 'keep_ours', label: 'Still here' },
  ],
  returned: [
    { choice: 'mark_returned', label: 'Mark as returned', isPrimary: true },
    { choice: 'keep_ours', label: 'Keep as left' },
  ],
}

const TAGS = {
  departed: { label: 'Not in Banner', tone: 'orangeStrong' },
  returned: { label: 'Back in Banner', tone: 'badger' },
}

function departureText(conflict) {
  if (conflict.kind === 'returned') {
    return `Marked as left on ${formatDate(conflict.leftOn)}, but Banner lists them as faculty again.`
  }

  return "Banner's faculty list no longer includes them."
}

function DepartureRow({ conflict, onResolve, isBusy }) {
  const tag = TAGS[conflict.kind]

  return (
    <li className="flex flex-wrap items-start justify-between gap-3 rounded-xl border border-badger-100 bg-white p-3">
      <div className="grid gap-0.5">
        <p className="flex flex-wrap items-center gap-2 font-semibold text-badger-800">
          {conflict.personName}
          <Pill tone={tag.tone}>{tag.label}</Pill>
        </p>
        <p className="text-sm text-gray-600">{conflict.existingEmail} | Banner ID {conflict.bannerId}</p>
        <p className="text-sm text-gray-700">{departureText(conflict)}</p>
      </div>
      <div className="flex flex-wrap gap-2">
        {ACTIONS[conflict.kind].map((action) => (
          <button
            key={action.choice}
            type="button"
            disabled={isBusy}
            onClick={() => onResolve([conflict.id], action.choice)}
            className={action.isPrimary ? PRIMARY_BUTTON : SECONDARY_BUTTON}
          >
            {action.label}
          </button>
        ))}
      </div>
    </li>
  )
}

function BannerConflictDepartures({ conflicts, onResolve, isBusy }) {
  if (conflicts.length === 0) {
    return <p className="text-sm text-gray-500">Nobody has left or come back.</p>
  }

  return (
    <ul className="grid gap-2">
      {conflicts.map((conflict) => (
        <DepartureRow key={conflict.id} conflict={conflict} onResolve={onResolve} isBusy={isBusy} />
      ))}
    </ul>
  )
}

export default BannerConflictDepartures
