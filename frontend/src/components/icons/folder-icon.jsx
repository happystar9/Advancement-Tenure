function FolderIcon({ className = 'h-4 w-4 shrink-0 text-badger-700' }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      strokeWidth="1.8"
      stroke="currentColor"
      className={className}
      aria-hidden="true"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M3 8.25A2.25 2.25 0 0 1 5.25 6h4.06c.4 0 .78.16 1.06.44L12 8.25h6.75A2.25 2.25 0 0 1 21 10.5v7.25A2.25 2.25 0 0 1 18.75 20H5.25A2.25 2.25 0 0 1 3 17.75V8.25Z"
      />
    </svg>
  )
}

export default FolderIcon
