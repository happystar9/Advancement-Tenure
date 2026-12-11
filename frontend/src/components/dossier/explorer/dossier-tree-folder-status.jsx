import Pill from '../../pill.jsx'

const STATUS_TONES = {
  success: 'greenSoft',
  required: 'pink',
  empty: 'rose',
  neutral: 'badgerSoft',
}

function StatusPill({ children, tone = 'neutral' }) {
  return (
    <Pill tone={STATUS_TONES[tone] ?? STATUS_TONES.neutral} size="xs" hasRing className="inline-flex">
      {children}
    </Pill>
  )
}

function PresenceMark({ fileCount }) {
  if (fileCount > 0) {
    return (
      <span className="inline-flex h-4 w-4 shrink-0 items-center justify-center text-green-700" aria-label="Has files">
        <svg viewBox="0 0 16 16" className="h-4 w-4" aria-hidden="true">
          <path d="M3.5 8.5 6.5 11.5 12.5 4.5" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </span>
    )
  }

  return <span className="inline-block h-4 w-4 shrink-0" />
}

export { StatusPill, PresenceMark }
