import BlockArrow from './block-arrow.jsx'

const LINE_COLOR = 'bg-slate-300'
const DARK_LINE_COLOR = 'bg-slate-400'
const ELBOW_GRID = 'lg:grid-cols-[minmax(0,1fr)_4rem_minmax(0,1fr)_4rem_minmax(0,1fr)]'

function HorizontalLine({ className, lineColor }) {
  return <div className={`absolute top-1/2 h-1 -translate-y-1/2 ${lineColor} ${className}`} />
}

// Wide screens: a line runs from the bottom of the last top-row card back to the first bottom-row card.
function ElbowLine({ isDark }) {
  const lineColor = isDark ? DARK_LINE_COLOR : LINE_COLOR
  const headColor = isDark ? 'text-slate-400' : 'text-slate-300'

  return (
    <div className={`hidden h-16 lg:grid ${ELBOW_GRID}`} aria-hidden="true">
      <div className="relative">
        <HorizontalLine className="right-0 left-1/2 -ml-0.5" lineColor={lineColor} />
        <div className="absolute top-1/2 bottom-0 left-1/2 flex -translate-x-1/2 flex-col items-center">
          <div className={`-mb-px w-1 flex-1 ${lineColor}`} />
          <svg viewBox="0 0 16 10" className={`h-2.5 w-4 shrink-0 ${headColor}`}>
            <path d="M0 0h16L8 10z" fill="currentColor" />
          </svg>
        </div>
      </div>
      <div className="relative"><HorizontalLine className="inset-x-0" lineColor={lineColor} /></div>
      <div className="relative"><HorizontalLine className="inset-x-0" lineColor={lineColor} /></div>
      <div className="relative"><HorizontalLine className="inset-x-0" lineColor={lineColor} /></div>
      <div className="relative">
        <HorizontalLine className="right-1/2 left-0 -mr-0.5" lineColor={lineColor} />
        <div className={`absolute top-0 bottom-1/2 left-1/2 w-1 -translate-x-1/2 ${lineColor}`} />
      </div>
    </div>
  )
}

// Joins the top row of steps to the bottom row so the steps read left to right on both rows.
function PathReturnConnector({ isDark = false }) {
  return (
    <>
      <ElbowLine isDark={isDark} />
      <div className="flex justify-center py-1 lg:hidden">
        <BlockArrow direction="down" isDark={isDark} />
      </div>
    </>
  )
}

export default PathReturnConnector
