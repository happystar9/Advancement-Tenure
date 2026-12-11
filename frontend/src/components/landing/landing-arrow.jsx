const MUTED_HEAD = 'text-slate-400'
const MUTED_SHAFT = 'bg-slate-400'

function ArrowHead({ className = '', isFilled = false, isLarge = false, isMuted = false }) {
  const filledColor = isMuted ? MUTED_HEAD : 'text-badger-700'
  const color = isFilled ? filledColor : 'text-badger-300'

  return (
    <svg
      viewBox="0 0 24 24"
      className={`${isLarge ? 'h-6 w-6' : 'h-4 w-4'} shrink-0 ${color} ${className}`}
      aria-hidden="true"
    >
      {isFilled ? (
        <path d="M8 5l10 7-10 7z" fill="currentColor" />
      ) : (
        <path
          d="M9 6l6 6-6 6"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      )}
    </svg>
  )
}

function LandingArrow({ direction = 'right', className = '', isFilled = false, isLarge = false, isMuted = false }) {
  const filledTone = isMuted ? MUTED_SHAFT : 'bg-badger-700'
  const tone = isFilled ? filledTone : 'bg-badger-300'

  if (direction === 'down') {
    return (
      <div className={`flex flex-col items-center ${className || 'h-12'}`} aria-hidden="true">
        <div className={`${isFilled ? 'w-0.5' : 'w-px'} flex-1 ${tone}`} />
        <ArrowHead className="rotate-90" isFilled={isFilled} isLarge={isLarge} isMuted={isMuted} />
      </div>
    )
  }

  const isLeft = direction === 'left'

  return (
    <div className={`flex w-full items-center ${isLeft ? 'flex-row-reverse' : ''}`} aria-hidden="true">
      <div className={`${isFilled ? 'h-0.5' : 'h-px'} flex-1 ${tone}`} />
      <ArrowHead className={isLeft ? 'rotate-180' : ''} isFilled={isFilled} isLarge={isLarge} isMuted={isMuted} />
    </div>
  )
}

export default LandingArrow
