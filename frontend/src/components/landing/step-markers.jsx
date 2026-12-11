function CurrentStepBadge() {
  return (
    <span className="mb-1 flex w-fit rounded-full bg-orange-500 px-2 py-0.5 text-[10px] font-semibold text-white">
      Current step
    </span>
  )
}

function StepStatusMark({ isChecked }) {
  if (isChecked) {
    return (
      <svg viewBox="0 0 16 16" className="h-4 w-4 shrink-0 text-green-700" aria-hidden="true">
        <path
          d="M3.5 8.5l3 3 6-6.5"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    )
  }

  return (
    <svg viewBox="0 0 16 16" className="h-4 w-4 shrink-0 text-red-600" aria-hidden="true">
      <path
        d="M4.5 4.5l7 7M11.5 4.5l-7 7"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      />
    </svg>
  )
}

function StepCheckItem({ isChecked, label }) {
  return (
    <li className="flex items-center gap-2 text-xs">
      <StepStatusMark isChecked={isChecked} />
      <span className="sr-only">{isChecked ? 'Completed' : 'Not completed'}</span>
      <span className={`whitespace-pre-line ${isChecked ? 'text-badger-800' : 'text-gray-500'}`}>{label}</span>
    </li>
  )
}

export { CurrentStepBadge, StepCheckItem }
export default CurrentStepBadge
