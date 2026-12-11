import { Icons } from '../icons/icons.jsx'

function ExpandChevron({ isOpen }) {
  return (
    <svg
      viewBox="0 0 20 20"
      fill="currentColor"
      className={`size-3.5 shrink-0 text-gray-400 transition-transform ${isOpen ? 'rotate-90' : ''}`}
      aria-hidden="true"
    >
      {Icons.ExpandChevron.map((d) => (
        <path key={d} strokeLinecap="round" strokeLinejoin="round" d={d}/>
      ))}
    </svg>
  )
}

export default ExpandChevron