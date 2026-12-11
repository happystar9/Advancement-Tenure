function StepParticipants({ participants = [] }) {
  if (!participants.length) return null

  return (
    <ul aria-label="Who is involved" className="my-2 space-y-1.5 text-xs font-medium">
      {participants.map(({ label, count }) => (
        <li key={label} className="grid gap-0.5">
          <span className="flex flex-wrap gap-0.5" aria-hidden="true">
            {Array.from({ length: count }, (_, index) => (
              <svg key={index} viewBox="0 0 24 24" className="h-5 w-5 shrink-0" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="7" r="3" />
                <path d="M5 21v-2a7 7 0 0 1 14 0v2" />
              </svg>
            ))}
          </span>
          <span>{label}<span className="sr-only"> · {count} {count === 1 ? 'person' : 'people'}</span></span>
        </li>
      ))}
    </ul>
  )
}

export default StepParticipants
