import StrokeIcon from '../../icons/stroke-icon.jsx'

function PaperclipIcon({ className = 'h-3.5 w-3.5 shrink-0' }) {
  return (
    <StrokeIcon className={className}>
      <path d="m18.375 12.739-7.693 7.693a4.5 4.5 0 0 1-6.364-6.364l10.94-10.94A3 3 0 1 1 19.5 7.372L8.552 18.32m.009-.01-.01.01m5.699-9.941-7.81 7.81a1.5 1.5 0 0 0 2.112 2.13" />
    </StrokeIcon>
  )
}

function PencilIcon({ className = 'h-4 w-4 shrink-0' }) {
  return (
    <StrokeIcon className={className}>
      <path d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L6.832 19.82a4.5 4.5 0 0 1-1.897 1.13l-2.685.8.8-2.685a4.5 4.5 0 0 1 1.13-1.897L16.863 4.487Z" />
    </StrokeIcon>
  )
}

function UploadIcon({ className = 'h-4 w-4 shrink-0' }) {
  return (
    <StrokeIcon className={className}>
      <path d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5m-13.5-9L12 3m0 0 4.5 4.5M12 3v13.5" />
    </StrokeIcon>
  )
}

function XIcon({ className = 'h-3.5 w-3.5 shrink-0' }) {
  return (
    <StrokeIcon className={className}>
      <path d="M6 18 18 6M6 6l12 12" />
    </StrokeIcon>
  )
}

export {
  PaperclipIcon,
  PencilIcon,
  UploadIcon,
  XIcon,
}
