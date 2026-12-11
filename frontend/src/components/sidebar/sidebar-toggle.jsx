function SidebarToggle({ isCollapsed, onToggle }) {
  if (!isCollapsed) {
    return null
  }

  return (
    <button
      type="button"
      onClick={onToggle}
      className="fixed left-2 top-4 z-[60] flex h-8 w-8 cursor-pointer items-center justify-center"
      aria-label="Expand sidebar">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="none"
        stroke="#1c4b7a"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="h-7 w-7"
        aria-hidden="true">
        <line x1="4" y1="6" x2="20" y2="6" />
        <line x1="4" y1="12" x2="20" y2="12" />
        <line x1="4" y1="18" x2="20" y2="18" />
      </svg>
    </button>
  )
}

export default SidebarToggle