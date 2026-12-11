import AtLetterCell from '../atc/at-letter-cell.jsx'
import AtRecommendationCell from '../atc/at-recommendation-cell.jsx'
import { daysUntil } from '../../lib/table/due-countdown.js'
import DueStamp from '../fet-forms/due-stamp.jsx'
import FetRosterCell from './fet-roster-cell.jsx'
import FetStepCell from './fet-step-cell.jsx'
import formatTableDate from '../../lib/table/format-table-date.js'
import OnFilePill from './on-file-pill.jsx'
import StatusDot from './status-dot.jsx'
import Pill from '../pill.jsx'
import { SMALL_PRIMARY_BUTTON, SMALL_SECONDARY_BUTTON } from '../button-styles.js'

const STRONG_ORANGE = { tone: 'orangeStrong' }
const STRONG_YELLOW = { tone: 'yellowStrong' }

const STATUS_COLOR = {
  'Not started': STRONG_ORANGE,
  'Draft saved': { tone: 'blue' },
  'In progress': STRONG_YELLOW,
  Submitted: { tone: 'green' },
  Due: STRONG_ORANGE,
  Overdue: { tone: 'red' },
}

const DOSSIER_STATUS_COLOR = {
  'Not submitted': STRONG_ORANGE,
  Submitted: { tone: 'blue' },
  Returned: { tone: 'red' },
  Approved: { tone: 'green' },
}

const FET_ASSIGNED_COLOR = {
  Assigned: { tone: 'green' },
  'Not assigned': STRONG_ORANGE,
}

const ADVANCEMENT_COLOR = {
  'Needs to opt in': STRONG_ORANGE,
  'Opted in': { tone: 'green' },
  'Not applying': { tone: 'neutral' },
}

function StatusPill({ value, colors = STATUS_COLOR }) {
  const color = colors[value]

  if (!color) {
    return value || '—'
  }

  return <Pill tone={color.tone} className={color.className}>{value}</Pill>
}

function responseStatusTone(row) {
  if (row.isAllResponsesIn) {
    return 'green'
  }

  if (row.isResponsesClosed) {
    return 'neutral'
  }

  return row.isLetterShared ? 'blue' : 'neutral'
}

function ResponseStatusPill({ value, row }) {
  if (!value) {
    return '—'
  }

  return <Pill tone={responseStatusTone(row)}>{value}</Pill>
}

function NotScheduled() {
  return <span className="text-gray-400">Not scheduled</span>
}

function ScheduledReview({ value }) {
  if (!value || value === '—') {
    return <NotScheduled />
  }

  return <span className="text-gray-800">{value}</span>
}

function DueCountdown({ value, row }) {
  if (daysUntil(value) === null) {
    return <NotScheduled />
  }

  return (
    <DueStamp
      value={value}
      isDone={Boolean(row.hasFinalDecision)}
      isOverdue={Boolean(row.isOverdue)}
      size="sm"
      isCompact
      className="whitespace-nowrap"
    />
  )
}

function DueDateCell({ value, isDone, isOverdue }) {
  if (daysUntil(value) === null) {
    return <span className="text-gray-400">—</span>
  }

  return <DueStamp value={value} isDone={isDone} isOverdue={isOverdue} size="sm" isCompact className="whitespace-nowrap" />
}

function RowButton({ label, isPrimary, onClick }) {
  return (
    <span className="flex justify-end">
      <button
        type="button"
        onClick={(event) => {
          event.stopPropagation()
          onClick()
        }}
        className={isPrimary ? SMALL_PRIMARY_BUTTON : SMALL_SECONDARY_BUTTON}
      >
        {label}
      </button>
    </span>
  )
}

function DatedNote({ value, note }) {
  return (
    <span className="flex flex-col">
      <span className="text-gray-800">{formatTableDate(value)}</span>
      {note?.text ? <span className={`text-[11px] ${note.className}`}>{note.text}</span> : null}
    </span>
  )
}

function ReviewCell({ column, row, onNavigate }) {
  const value = column.value ? column.value(row) : row[column.key]

  if (column.cell === 'at-recommendation') {
    return <AtRecommendationCell row={row} />
  }

  if (column.cell === 'at-letter') {
    return <AtLetterCell row={row} />
  }

  if (column.cell === 'fet-roster') {
    return <FetRosterCell row={row} />
  }

  if (column.cell === 'fet-step') {
    return <FetStepCell row={row} />
  }

  if (column.cell === 'status') {
    return <StatusPill value={value} />
  }

  if (column.cell === 'response-status') {
    return <ResponseStatusPill value={value} row={row} />
  }

  if (column.cell === 'dossier-status') {
    return <StatusPill value={value} colors={DOSSIER_STATUS_COLOR} />
  }

  if (column.cell === 'fet-assigned') {
    return <StatusPill value={value} colors={FET_ASSIGNED_COLOR} />
  }

  if (column.cell === 'advancement') {
    return <StatusPill value={value} colors={ADVANCEMENT_COLOR} />
  }

  if (column.cell === 'on-file') {
    return <OnFilePill isOnFile={Boolean(row[column.key])} />
  }

  if (column.cell === 'status-dot') {
    return <StatusDot value={value} />
  }

  if (column.cell === 'scheduled-review') {
    return <ScheduledReview value={value} />
  }

  if (column.cell === 'countdown') {
    return <DueCountdown value={value} row={row} />
  }

  if (column.cell === 'step-due' || column.cell === 'deadline') {
    return (
      <DueDateCell
        value={value}
        isDone={Boolean(column.isDone?.(row))}
        isOverdue={Boolean(column.overdueKey && row[column.overdueKey])}
      />
    )
  }

  if (column.cell === 'date') {
    return formatTableDate(value)
  }

  if (column.cell === 'dated-note') {
    return <DatedNote value={value} note={column.note?.(row)} />
  }

  if (column.cell === 'action-button') {
    return (
      <RowButton
        label={column.actionLabel(row)}
        isPrimary={column.isPrimary?.(row) ?? true}
        onClick={() => onNavigate?.(row)}
      />
    )
  }

  return value ?? '—'
}

export default ReviewCell
