function ImageFileIcon({ className = 'h-4 w-4 shrink-0 text-badger-700' }) {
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
        d="M4.5 7.25A2 2 0 0 1 6.5 5.25h11a2 2 0 0 1 2 2v9.5a2 2 0 0 1-2 2h-11a2 2 0 0 1-2-2v-9.5Z"
      />
      <circle cx="9" cy="9.4" r="1.7" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M4.9 16.2 9.2 12.4 12.6 15.2 15.4 12.8 19.1 16.4" />
    </svg>
  )
}

export default ImageFileIcon
