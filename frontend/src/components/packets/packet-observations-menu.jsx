import { useRef, useState } from 'react'
import useCloseOnOutside from '../../hooks/use-close-on-outside.js'
import { observationMenuItems } from '../../lib/table/packet-pieces.js'
import { PacketAction } from './packet-row.jsx'
import openInNewTab from '../../lib/open-in-new-tab.js'

function PacketObservationsMenu({ reviewId, observations, onViewFile }) {
  const wrapperRef = useRef(null)
  const [isOpen, setIsOpen] = useState(false)
  const items = observationMenuItems(observations, reviewId)

  useCloseOnOutside(wrapperRef, isOpen, () => setIsOpen(false))

  function choose(item) {
    setIsOpen(false)

    if (item.docId) {
      onViewFile(item.docId)
      return
    }

    openInNewTab(item.viewPath)
  }

  if (items.length === 0) {
    return null
  }

  return (
    <div ref={wrapperRef} className="relative">
      <PacketAction label="View observations" onClick={() => setIsOpen((current) => !current)} />
      {isOpen ? (
        <ul role="menu" className="absolute right-0 z-20 mt-2 w-72 overflow-hidden rounded-xl border border-badger-100 bg-white py-1 shadow-lg">
          {items.map((item) => (
            <li key={item.key}>
              <button type="button" role="menuitem" onClick={() => choose(item)}
                className="block w-full cursor-pointer px-3 py-2 text-left text-sm text-badger-800 hover:bg-badger-50">
                <span className="block font-medium">{item.label}</span>
                {item.detail ? <span className="block text-xs text-gray-500">{item.detail}</span> : null}
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}

export default PacketObservationsMenu
