import { Icons } from '../icons/icons.jsx'

function SidebarIcon({ name, className = 'h-5 w-5 shrink-0' }) {
  const paths = Icons[name]

  if (!paths) {
    return null
  }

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
      {paths.map((d) => (
        <path key={d} strokeLinecap="round" strokeLinejoin="round" d={d} />
      ))}
    </svg>
  )
}

export default SidebarIcon