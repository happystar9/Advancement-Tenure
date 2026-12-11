import { useState } from 'react'
import ExpandChevron from '../../table/expand-chevron.jsx'

const LINK_CLASS = 'cursor-pointer font-semibold text-badger-800 underline-offset-2 hover:text-orange-700 hover:underline'

const TIME_UNITS = [
  ['year', 365 * 24 * 60 * 60],
  ['month', 30 * 24 * 60 * 60],
  ['week', 7 * 24 * 60 * 60],
  ['day', 24 * 60 * 60],
  ['hour', 60 * 60],
  ['minute', 60],
]

const RELATIVE_TIME = new Intl.RelativeTimeFormat(undefined, { numeric: 'auto' })

function timeAgo(value) {
  const seconds = Math.round((new Date(value).getTime() - Date.now()) / 1000)
  const unit = TIME_UNITS.find(([, size]) => Math.abs(seconds) >= size)

  if (!unit) {
    return 'just now'
  }

  return RELATIVE_TIME.format(Math.round(seconds / unit[1]), unit[0])
}

function exactTime(value) {
  return new Date(value).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

function ReasonBadge({ label }) {
  return (
    <span className="rounded-md bg-orange-100 px-2 py-0.5 text-[11px] font-semibold text-orange-800 ring-1 ring-orange-200">
      {label}
    </span>
  )
}

function TargetText({ entry, onFilterRecord }) {
  if (!entry.targetLabel) {
    return null
  }

  if (!entry.target) {
    return <span>{entry.targetLabel}</span>
  }

  return (
    <button
      type="button"
      onClick={(event) => {
        event.stopPropagation()
        onFilterRecord(entry)
      }}
      className={LINK_CLASS}
    >
      {entry.targetLabel}
    </button>
  )
}

function EntrySentence({ entry, onFilterRecord }) {
  return (
    <p className="text-sm text-gray-700">
      <span className="font-semibold text-badger-800">{entry.actor.name}</span>
      {entry.actor.roleLabel ? <span className="text-gray-500"> ({entry.actor.roleLabel})</span> : null}
      {entry.actingAs ? (
        <span className="text-gray-500">
          {' '}acting as <span className="font-semibold text-gray-700">{entry.actingAs.name}</span>
          {entry.actingAs.roleLabel ? `, ${entry.actingAs.roleLabel}` : ''}
        </span>
      ) : null}
      {' '}{entry.verb}{' '}
      <TargetText entry={entry} onFilterRecord={onFilterRecord} />
    </p>
  )
}

function EntryDetails({ entry }) {
  return (
    <dl onClick={(event) => event.stopPropagation()} className="mt-3 grid cursor-auto gap-x-6 gap-y-1.5 rounded-lg bg-badger-50 px-4 py-3 text-xs sm:grid-cols-[max-content_1fr]">
      <dt className="font-semibold text-gray-500">When</dt>
      <dd className="text-gray-800">{exactTime(entry.createdAt)}</dd>

      {entry.target ? (
        <>
          <dt className="font-semibold text-gray-500">Record</dt>
          <dd className="text-gray-800">{entry.targetLabel} (#{entry.target.rowId})</dd>
        </>
      ) : null}

      {entry.details.map((row) => (
        <div key={row.label} className="contents">
          <dt className="font-semibold text-gray-500">{row.label}</dt>
          <dd className="break-words text-gray-800">{row.value}</dd>
        </div>
      ))}
    </dl>
  )
}

function AuditLogEntry({ entry, onFilterRecord }) {
  const [isOpen, setIsOpen] = useState(false)

  function toggleRow() {
    if (window.getSelection()?.toString()) {
      return
    }

    setIsOpen(!isOpen)
  }

  return (
    <li onClick={toggleRow} className="cursor-pointer border-b border-badger-100 px-4 py-3 last:border-b-0 hover:bg-badger-50/50">
      <div className="flex items-start gap-3">
        <button
          type="button"
          aria-expanded={isOpen}
          aria-label={isOpen ? 'Hide details' : 'Show details'}
          onClick={(event) => {
            event.stopPropagation()
            setIsOpen(!isOpen)
          }}
          className="mt-1 cursor-pointer rounded p-0.5 hover:bg-badger-50"
        >
          <ExpandChevron isOpen={isOpen} />
        </button>

        <div className="min-w-0 flex-1">
          <EntrySentence entry={entry} onFilterRecord={onFilterRecord} />
          {entry.summary ? <p className="mt-0.5 text-xs text-gray-500">{entry.summary}</p> : null}
          {entry.reasons.length > 0 ? (
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {entry.reasons.map((reason) => <ReasonBadge key={reason.key} label={reason.label} />)}
            </div>
          ) : null}
          {isOpen ? <EntryDetails entry={entry} /> : null}
        </div>

        <time dateTime={entry.createdAt} title={exactTime(entry.createdAt)} className="shrink-0 text-xs text-gray-500">
          {timeAgo(entry.createdAt)}
        </time>
      </div>
    </li>
  )
}

export default AuditLogEntry
