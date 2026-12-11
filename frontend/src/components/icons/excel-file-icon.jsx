function ExcelFileIcon({ className = 'h-4 w-4 shrink-0 text-badger-700' }) {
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
        d="M5.25 5.25h13.5v13.5H5.25Z"
      />
      <path strokeLinecap="round" d="M5.25 12h13.5M12 5.25v13.5" />
    </svg>
  )
}

export default ExcelFileIcon
