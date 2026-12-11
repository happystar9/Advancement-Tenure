import { useState } from 'react'
import Pill from '../../pill.jsx'
import useReviewSelection from '../../../hooks/admin/use-review-selection.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON, formatDate } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'

const OFFICE_LABELS = { department_chair: 'Chair', division_dean: 'Dean' }

const ADD = { choice: 'add', label: 'Add', bulkLabel: 'Add selected', isPrimary: true, kind: 'new_person' }
const SAME_PERSON = {
  choice: 'same_person', label: 'Same person', bulkLabel: 'Same person for selected', isPrimary: true, kind: 'email_collision',
}
const IGNORE = { choice: 'ignore', label: 'Ignore', bulkLabel: 'Ignore selected' }
const RESTORE = { choice: 'restore', label: 'Restore', bulkLabel: 'Restore selected', isPrimary: true }

const ROW_ACTIONS = {
  new_person: [ADD, IGNORE],
  email_collision: [SAME_PERSON, IGNORE],
}

const MODES = {
  review: { empty: 'No new people from Banner.', bulkActions: [ADD, SAME_PERSON, IGNORE] },
  ignored: { empty: 'Nobody is ignored.', bulkActions: [RESTORE] },
}

const KIND_TAGS = {
  new_person: { label: 'New', tone: 'badger' },
  email_collision: { label: 'Email in use', tone: 'orangeStrong' },
}

function rowActionsFor(conflict, mode) {
  return mode === 'ignored' ? [RESTORE] : (ROW_ACTIONS[conflict.kind] ?? [IGNORE])
}

// A bulk action only touches the selected rows it applies to, e.g. Add skips email collisions.
function idsForAction(action, selectedIds, conflicts) {
  if (!action.kind) {
    return selectedIds
  }

  const matching = new Set(conflicts.filter((conflict) => conflict.kind === action.kind).map((conflict) => conflict.id))

  return selectedIds.filter((id) => matching.has(id))
}

function KindTag({ kind }) {
  const tag = KIND_TAGS[kind]

  if (!tag) {
    return null
  }

  return <Pill tone={tag.tone}>{tag.label}</Pill>
}

function bannerDetails(row) {
  const offices = (row.offices || []).map((office) => OFFICE_LABELS[office] || office)
  const parts = [
    row.department,
    row.rank,
    row.tenure_status,
    row.employee_class,
    row.first_hire_date ? `Start date ${formatDate(row.first_hire_date)}` : '',
    ...offices,
  ]

  return parts.filter(Boolean).join(' | ')
}

function PersonText({ conflict }) {
  const row = conflict.bannerRow || {}

  return (
    <div className="grid gap-0.5">
      <p className="flex flex-wrap items-center gap-2 font-semibold text-badger-800">
        {conflict.bannerName || conflict.personName}
        <KindTag kind={conflict.kind} />
      </p>
      <p className="text-sm text-gray-600">{row.email} | Banner ID {conflict.bannerId}</p>
      <p className="text-xs text-gray-500">{bannerDetails(row)}</p>
      {conflict.kind === 'email_collision' && (
        <p className="text-sm text-orange-800">
          This email already belongs to {conflict.personName} ({conflict.existingEmail}) in our records.
        </p>
      )}
    </div>
  )
}

// The track a new person is added with: the admin's pick, else what Banner sent.
function NewPersonTrack({ conflict, trackChoices, track, onChange }) {
  const bannerTrack = conflict.bannerRow?.tenure_status || ''

  if (conflict.kind !== 'new_person' || trackChoices.length === 0) {
    return null
  }

  return (
    <label className="flex items-center gap-2 text-xs font-medium text-gray-700">
      Track
      <select
        aria-label={`Track for ${conflict.bannerName || conflict.personName}`}
        value={track ?? bannerTrack}
        onChange={(event) => onChange(conflict.id, event.target.value)}
        className="cursor-pointer rounded-lg border border-gray-300 p-1 text-sm font-normal"
      >
        {!bannerTrack && <option value="">No track</option>}
        {trackChoices.map((choice) => <option key={choice} value={choice}>{choice}</option>)}
      </select>
    </label>
  )
}

function ActionButtons({ actions, onChoose, isBusy }) {
  return (
    <div className="flex flex-wrap gap-2">
      {actions.map((action) => (
        <button
          key={action.choice}
          type="button"
          disabled={isBusy}
          onClick={() => onChoose(action.choice)}
          className={action.isPrimary ? PRIMARY_BUTTON : SECONDARY_BUTTON}
        >
          {action.label}
        </button>
      ))}
    </div>
  )
}

function PersonRow({ conflict, mode, selection, trackPicks, onResolve, isBusy }) {
  return (
    <li className="flex flex-wrap items-start justify-between gap-3 rounded-xl border border-badger-100 bg-white p-3">
      <label className="flex cursor-pointer items-start gap-3">
        <input
          type="checkbox"
          aria-label={`Select ${conflict.bannerName || conflict.personName}`}
          className="mt-1 cursor-pointer accent-orange-600"
          checked={selection.isSelected(conflict.id)}
          onChange={() => selection.toggle(conflict.id)}
        />
        <PersonText conflict={conflict} />
      </label>
      <div className="flex flex-wrap items-center gap-3">
        {mode === 'review' && (
          <NewPersonTrack
            conflict={conflict}
            trackChoices={trackPicks.choices}
            track={trackPicks.picked[conflict.id]}
            onChange={trackPicks.pick}
          />
        )}
        <ActionButtons
          actions={rowActionsFor(conflict, mode)}
          onChoose={(choice) => onResolve([conflict.id], choice, undefined, trackPicks.forIds([conflict.id]))}
          isBusy={isBusy}
        />
      </div>
    </li>
  )
}

// Only picks that are set are sent; "No track" leaves the person's track blank like Banner.
function picksFor(picked, ids) {
  return Object.fromEntries(ids.filter((id) => picked[id]).map((id) => [id, picked[id]]))
}

function BannerConflictPeople({ conflicts, mode, trackChoices = [], onResolve, isBusy }) {
  const selection = useReviewSelection(conflicts.map((conflict) => conflict.id))
  const [picked, setPicked] = useState({})
  const { bulkActions, empty } = MODES[mode]
  const trackPicks = {
    choices: trackChoices,
    picked,
    pick: (id, track) => setPicked((current) => ({ ...current, [id]: track })),
    forIds: (ids) => picksFor(picked, ids),
  }

  if (conflicts.length === 0) {
    return <p className="text-sm text-gray-500">{empty}</p>
  }

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-badger-100 bg-white px-4 py-3">
        <label className="flex cursor-pointer items-center gap-2 text-sm text-gray-700">
          <input
            type="checkbox"
            className="cursor-pointer accent-orange-600"
            checked={selection.isAllVisible}
            onChange={(event) => selection.setAllVisible(event.target.checked)}
          />
          Select all {conflicts.length} shown
        </label>
        <div className="flex flex-wrap gap-2">
          {bulkActions.map((action) => {
            const ids = idsForAction(action, selection.selectedVisible, conflicts)

            return (
              <button
                key={action.choice}
                type="button"
                disabled={ids.length === 0 || isBusy}
                onClick={() => onResolve(ids, action.choice, selection.clear, trackPicks.forIds(ids))}
                className={action.isPrimary ? PRIMARY_BUTTON : SECONDARY_BUTTON}
              >
                {action.bulkLabel} ({ids.length})
              </button>
            )
          })}
        </div>
      </div>
      <ul className="grid gap-2">
        {conflicts.map((conflict) => (
          <PersonRow
            key={conflict.id}
            conflict={conflict}
            mode={mode}
            selection={selection}
            trackPicks={trackPicks}
            onResolve={onResolve}
            isBusy={isBusy}
          />
        ))}
      </ul>
    </div>
  )
}

export default BannerConflictPeople
