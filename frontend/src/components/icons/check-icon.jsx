import StrokeIcon from './stroke-icon.jsx'

function CheckIcon({ className = 'h-3 w-3 shrink-0', strokeWidth }) {
  return (
    <StrokeIcon className={className} strokeWidth={strokeWidth}>
      <path d="m4.5 12.75 6 6 9-13.5" />
    </StrokeIcon>
  )
}

export default CheckIcon
