import useDelayedFlag from '../hooks/use-delayed-flag.js'

// A slim bar shown while a slow request runs. With a percent it fills; without one it slides.
function ProgressBar({ isActive, percent = null, label = 'Working', className = '' }) {
  const isShown = useDelayedFlag(isActive)

  if (!isShown) {
    return null
  }

  const hasPercent = typeof percent === 'number'

  return (
    <div
      className={`h-1 overflow-hidden rounded-full bg-badger-100 ${className}`}
      role="progressbar"
      aria-label={label}
      aria-valuemin={hasPercent ? 0 : undefined}
      aria-valuemax={hasPercent ? 100 : undefined}
      aria-valuenow={hasPercent ? percent : undefined}>
      {hasPercent ? (
        <div className="h-full rounded-full bg-badger-600 transition-[width] duration-300" style={{ width: `${percent}%` }} />
      ) : (
        <div className="h-full w-1/3 animate-upload-progress rounded-full bg-badger-600" />
      )}
    </div>
  )
}

export default ProgressBar
