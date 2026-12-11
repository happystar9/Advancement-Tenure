import SharedCheckIcon from '../icons/check-icon.jsx'
import StrokeIcon from '../icons/stroke-icon.jsx'

const STROKE_WIDTH = '2.5'

export function CheckIcon({ className = 'h-3.5 w-3.5' }) {
  return <SharedCheckIcon className={className} strokeWidth={STROKE_WIDTH} />
}

export function CrossIcon({ className = 'h-3.5 w-3.5' }) {
  return (
    <StrokeIcon className={className} strokeWidth={STROKE_WIDTH}>
      <path d="M6 6l12 12" />
      <path d="M18 6L6 18" />
    </StrokeIcon>
  )
}

export function PlusIcon({ className = 'h-3.5 w-3.5' }) {
  return (
    <StrokeIcon className={className} strokeWidth={STROKE_WIDTH}>
      <path d="M12 5v14" />
      <path d="M5 12h14" />
    </StrokeIcon>
  )
}
