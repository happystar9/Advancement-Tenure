import StrokeIcon from './stroke-icon.jsx'

function ExternalLinkIcon({ className = 'h-4 w-4 shrink-0', strokeWidth }) {
  return (
    <StrokeIcon className={className} strokeWidth={strokeWidth}>
      <path d="M13.5 6H5.25A2.25 2.25 0 0 0 3 8.25v10.5A2.25 2.25 0 0 0 5.25 21h10.5A2.25 2.25 0 0 0 18 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25" />
    </StrokeIcon>
  )
}

export default ExternalLinkIcon
