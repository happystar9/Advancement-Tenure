import { displayReviewType } from '../../lib/dossier/review-label.js'
import FacultyPhoto from '../faculty-photo.jsx'
import DueStamp from '../fet-forms/due-stamp.jsx'
import PacketSharePointButton from '../packets/packet-sharepoint-button.jsx'
import { AA_STATUS } from '../../lib/review-status.js'
import { isBlank } from '../../lib/blank-value.js'

const DOSSIER_STATUS_LABELS = {
  [AA_STATUS.pending]: 'Dossier with Academic Affairs',
  [AA_STATUS.returned]: 'Dossier returned',
}

// Below xl the pills, status, and dates wrap onto a second line under the name.
const ROW_COLUMNS =
  'xl:grid-cols-[auto_minmax(0,1fr)_minmax(0,11rem)_minmax(0,12rem)_minmax(0,13rem)]'

const PHOTO_SIZE_CLASS = 'w-12'

const PILL_CLASS =
  'max-w-full truncate whitespace-nowrap rounded-full border border-gray-300 px-2 py-0.5 text-[11px] font-medium text-gray-700'

const FORWARDED_GROUPS = new Set(['needs-forwarding', 'awaiting-decisions', 'awaiting-board'])

function statusLabel(row) {
  if (FORWARDED_GROUPS.has(row.fetGroup)) {
    return row.fetOutcome || row.fetStepLabel
  }

  if (row.fetGroup === 'dossier') {
    return DOSSIER_STATUS_LABELS[row.aaStatus] ?? `Dossier not submitted (${row.dossierPercent ?? 0}%)`
  }

  return row.fetStepLabel
}

function showTitleWhenTruncated(event) {
  const pill = event.currentTarget

  // An empty title would hide the row's hint, so drop the attribute when nothing is cut off.
  if (pill.scrollWidth > pill.clientWidth) {
    pill.title = pill.textContent
    return
  }

  pill.removeAttribute('title')
}

function advancementLast(label) {
  const parts = label.split(' + ').map((part) => part.trim())
  const isAdvancement = (part) => part.startsWith('Advancement')

  return [...parts.filter((part) => !isAdvancement(part)), ...parts.filter(isAdvancement)].join(' + ')
}

function ReviewTypePill({ row }) {
  const label = advancementLast(String(displayReviewType(row) || '').trim())

  if (!label) {
    return null
  }

  return (
    <span onMouseEnter={showTitleWhenTruncated} className={PILL_CLASS}>
      {label}
    </span>
  )
}

function PersonSummary({ row, onNameClick }) {
  const details = [row.rank, row.department, row.track].filter((value) => !isBlank(value))
  const team = [
    !isBlank(row.fetLead) ? `Lead: ${row.fetLead}` : '',
    !isBlank(row.fetTeam) ? `Members: ${row.fetTeam}` : '',
  ].filter(Boolean)

  return (
    <div className="min-w-0 flex-1">
      <button
        type="button"
        onClick={(event) => {
          event.stopPropagation()
          onNameClick?.(row, event)
        }}
        className="block max-w-full cursor-pointer truncate text-left text-sm font-semibold text-blue-700 hover:text-orange-700 hover:underline"
      >
        {row.name || '—'}
      </button>
      <p className="truncate text-xs text-gray-500">{details.join(' · ')}</p>
      {team.length > 0 ? (
        <p onMouseEnter={showTitleWhenTruncated} className="truncate text-xs text-gray-500">{team.join(' · ')}</p>
      ) : null}
    </div>
  )
}

function StatusDot({ row }) {
  return (
    <span className="inline-flex items-center gap-2 text-xs font-medium text-gray-800">
      <span className="size-1.5 shrink-0 rounded-full bg-badger-400" aria-hidden="true" />
      {statusLabel(row) || '—'}
    </span>
  )
}

function DueDates({ row }) {
  return (
    <div className="flex flex-col items-start gap-1.5 text-xs">
      {!isBlank(row.fetStepDue) ? (
        <DueStamp value={row.fetStepDue} label="Step" isDone={Boolean(row.isFinished)}
          isOverdue={Boolean(row.isFetStepOverdue)} size="sm" />
      ) : null}
      {!isBlank(row.fetPacketDue) ? (
        <DueStamp value={row.fetPacketDue} label="Packet" isDone={Boolean(row.isFetForward)}
          isOverdue={Boolean(row.isFetPacketOverdue)} size="sm" />
      ) : (
        <p className="text-[11px] text-gray-500">Packet due not set</p>
      )}
    </div>
  )
}

function FetTeamRow({ row, hint, onOpen, onNameClick }) {
  return (
    <li
      title={hint}
      onClick={(event) => onOpen?.(row, event)}
      className={`grid cursor-pointer grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 gap-y-2 px-4 py-3 transition-colors hover:bg-badger-50 ${ROW_COLUMNS} ${
        row.isBehind ? 'shadow-[inset_4px_0_0_var(--color-red-400)]' : ''
      }`}
    >
      <FacultyPhoto photoUrl={row.photoUrl} name={row.name} sizeClass={PHOTO_SIZE_CLASS} />
      <PersonSummary row={row} onNameClick={onNameClick ?? onOpen} />

      <div className="order-3 col-span-2 flex flex-wrap items-center gap-x-6 gap-y-2 pl-16 xl:order-none xl:contents">
        <div className="flex min-w-0">
          <ReviewTypePill row={row} />
        </div>

        <div className="flex min-w-0 flex-col items-start gap-1.5">
          <StatusDot row={row} />
          <PacketSharePointButton row={row} />
        </div>
        <div className="min-w-0"><DueDates row={row} /></div>
      </div>
    </li>
  )
}

export default FetTeamRow
