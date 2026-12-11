function PptxFileIcon({ className = 'h-4 w-4 shrink-0 text-badger-700' }) {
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
      <path strokeLinecap="round" strokeLinejoin="round" d="M3.25 6.5h11.2a1.25 1.25 0 0 1 1.25 1.25V13" />
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M7.25 9.25h12a1.5 1.5 0 0 1 1.5 1.5v7.25a1.5 1.5 0 0 1-1.5 1.5h-12a1.5 1.5 0 0 1-1.5-1.5v-7.25a1.5 1.5 0 0 1 1.5-1.5Z"
      />
    </svg>
  )
}

export default PptxFileIcon
