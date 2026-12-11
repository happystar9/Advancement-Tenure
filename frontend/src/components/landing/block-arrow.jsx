const ARROW_COLOR = 'text-slate-300'
const SHAFT_COLOR = 'bg-slate-300'
const DARK_ARROW_COLOR = 'text-slate-400'
const DARK_SHAFT_COLOR = 'bg-slate-400'

function ArrowHead({ direction, isDark = false }) {
  const path = direction === 'down' ? 'M0 0h20L10 14z' : 'M0 0l14 10L0 20z'
  const box = direction === 'down' ? '0 0 20 14' : '0 0 14 20'
  const size = direction === 'down' ? 'h-3.5 w-5' : 'h-5 w-3.5'

  return (
    <svg viewBox={box} className={`${size} shrink-0 ${isDark ? DARK_ARROW_COLOR : ARROW_COLOR}`} aria-hidden="true">
      <path d={path} fill="currentColor" />
    </svg>
  )
}

// A thick grey arrow that points right or down and stretches to fill its box.
function BlockArrow({ direction = 'right', className = '', isDark = false }) {
  const shaftColor = isDark ? DARK_SHAFT_COLOR : SHAFT_COLOR

  if (direction === 'down') {
    return (
      <div className={`flex flex-col items-center ${className || 'h-12'}`} aria-hidden="true">
        <div className={`-mb-px w-1.5 flex-1 rounded-t-full ${shaftColor}`} />
        <ArrowHead direction="down" isDark={isDark} />
      </div>
    )
  }

  return (
    <div className={`flex w-full items-center ${className}`} aria-hidden="true">
      <div className={`-mr-px h-1.5 flex-1 rounded-l-full ${shaftColor}`} />
      <ArrowHead direction="right" isDark={isDark} />
    </div>
  )
}

export default BlockArrow
