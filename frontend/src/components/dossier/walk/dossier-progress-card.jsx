const RING_RADIUS = 26
const RING_LENGTH = 2 * Math.PI * RING_RADIUS

const SHORT_LABELS = {
  'Faculty Development Plan (From the last 3 years)': 'Faculty Development Plan',
  'Self-evaluations (Forms A1 and A2)': 'Self-evaluations (Form A1 / A2)',
}

function progressLabel(row) {
  return SHORT_LABELS[row.label] || row.displayName
}

function ProgressRing({ percent }) {
  const filled = (RING_LENGTH * percent) / 100

  return (
    <div className="relative h-16 w-16 shrink-0">
      <svg viewBox="0 0 64 64" className="h-16 w-16 -rotate-90" aria-hidden="true">
        <circle cx="32" cy="32" r={RING_RADIUS} fill="none" strokeWidth="7" className="stroke-badger-100" />
        <circle
          cx="32"
          cy="32"
          r={RING_RADIUS}
          fill="none"
          strokeWidth="7"
          strokeLinecap="round"
          strokeDasharray={`${filled} ${RING_LENGTH}`}
          className="stroke-badger-800"
        />
      </svg>
      <span className="absolute inset-0 flex items-center justify-center text-sm font-semibold text-badger-800">
        {percent}%
      </span>
    </div>
  )
}

function CheckCircle({ isDone }) {
  if (!isDone) {
    return <span className="h-4 w-4 shrink-0 rounded-full border-2 border-gray-300" aria-hidden="true" />
  }

  return (
    <svg viewBox="0 0 16 16" className="h-4 w-4 shrink-0" aria-hidden="true">
      <circle cx="8" cy="8" r="8" className="fill-badger-800" />
      <path d="M4.5 8.2 7 10.5l4.5-5" fill="none" stroke="white" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

function RequiredItem({ row, isNext }) {
  const isDone = row.fileCount > 0
  const labelClass = isDone ? 'text-gray-500 line-through' : isNext ? 'font-semibold text-badger-800' : 'text-gray-700'

  return (
    <li className={`flex items-center gap-2.5 rounded-lg px-2 py-1.5 ${isNext ? 'bg-badger-50' : ''}`}>
      <CheckCircle isDone={isDone} />
      <span className={`min-w-0 flex-1 text-sm ${labelClass}`}>
        {progressLabel(row)}
        <span className="sr-only">{isDone ? ' (done)' : ' (missing)'}</span>
      </span>
      {isNext ? <span className="text-[10px] font-semibold uppercase tracking-wide text-badger-800">Next</span> : null}
    </li>
  )
}

function remainingCopy(left, isOwnDossier) {
  const owner = isOwnDossier ? 'your' : 'the'

  if (left === 0) {
    return `Every required item has files. ${isOwnDossier ? 'Your' : 'The'} dossier is review-ready.`
  }

  return `${left} ${left === 1 ? 'item' : 'items'} left before ${owner} dossier is review-ready.`
}

function DossierProgressCard({ progress, isOwnDossier = true }) {
  const requiredRows = progress.rows.filter((row) => row.requirement === 'required')
  const left = progress.requiredTotal - progress.requiredFilled
  const nextRow = isOwnDossier ? requiredRows.find((row) => row.fileCount === 0) : null

  return (
    <aside aria-label="Dossier progress" className="rounded-2xl border border-badger-100 bg-white p-4 lg:sticky lg:top-4">
      <div className="flex items-center gap-4">
        <ProgressRing percent={progress.requiredPercent} />
        <div>
          <p className="text-base font-semibold text-badger-800">
            {progress.requiredFilled} of {progress.requiredTotal} required
          </p>
          <p className="text-xs text-gray-600">{remainingCopy(left, isOwnDossier)}</p>
        </div>
      </div>
      <ul className="mt-4 grid gap-0.5">
        {requiredRows.map((row) => (
          <RequiredItem key={row.label} row={row} isNext={row === nextRow} />
        ))}
      </ul>
      <div className="mt-4 flex items-start justify-between gap-3 border-t border-badger-100 pt-3">
        <p className="text-[11px] font-semibold uppercase tracking-wide text-gray-500">Optional evidence</p>
        <p className="text-xs text-gray-600">
          <span className="font-semibold text-gray-800">{progress.optionalFilled} of {progress.optionalTotal}</span>
          {' '}sections have files
        </p>
      </div>
    </aside>
  )
}

export default DossierProgressCard
