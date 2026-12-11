import { useLayoutEffect, useRef, useState } from 'react'
import useCloseOnOutside from '../../hooks/use-close-on-outside.js'

const EDGE_GAP = 8
const CHOICE_CLASS = 'w-full cursor-pointer px-4 py-2.5 text-left text-sm text-badger-800 hover:bg-badger-50 focus:bg-badger-50 focus:outline-none'
const DISABLED_CHOICE_CLASS = 'w-full cursor-not-allowed bg-gray-50 px-4 py-2.5 text-left text-sm text-gray-400'

function clampedPosition(menu, x, y) {
  const { width, height } = menu.getBoundingClientRect()
  const left = Math.min(x, window.innerWidth - width - EDGE_GAP)
  const top = y + height + EDGE_GAP > window.innerHeight ? y - height : y

  return { left: Math.max(EDGE_GAP, left), top: Math.max(EDGE_GAP, top) }
}

function FetTeamChooser({ chooser, onClose }) {
  const menuRef = useRef(null)
  const [position, setPosition] = useState(null)
  useCloseOnOutside(menuRef, true, () => onClose(), { shouldCloseOnScroll: true })

  useLayoutEffect(() => {
    if (menuRef.current) {
      setPosition(clampedPosition(menuRef.current, chooser.x, chooser.y))
      menuRef.current.querySelector('button:not(:disabled)')?.focus()
    }
  }, [chooser.x, chooser.y])

  function choose(choice) {
    onClose()
    choice.onClick(chooser.row)
  }

  return (
    <ul
      ref={menuRef}
      role="menu"
      aria-label={`Options for ${chooser.row.name}`}
      style={{ left: position?.left ?? chooser.x, top: position?.top ?? chooser.y, visibility: position ? 'visible' : 'hidden' }}
      className="fixed z-50 w-48 overflow-hidden rounded-xl border border-badger-200 bg-white shadow-lg"
    >
      {chooser.choices.map((choice) => (
        <li key={choice.label} role="none" className="border-t border-badger-100 first:border-t-0">
          <button
            type="button"
            role="menuitem"
            disabled={choice.isDisabled}
            aria-disabled={choice.isDisabled || undefined}
            onClick={() => choose(choice)}
            className={choice.isDisabled ? DISABLED_CHOICE_CLASS : CHOICE_CLASS}
          >
            {choice.label}
          </button>
        </li>
      ))}
    </ul>
  )
}

export default FetTeamChooser
