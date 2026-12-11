import { useRef, useState } from 'react'
import { FET_TILE_TONE_CLASS, HOVER_CARD_CLASS } from '../card-styles.js'
import DueStamp from '../fet-forms/due-stamp.jsx'
import InitialsAvatar from '../initials-avatar.jsx'
import { CrossIcon } from '../fet-create/fet-icons.jsx'
import useCloseOnOutside from '../../hooks/use-close-on-outside.js'
import useServedFets from '../../hooks/landing/use-served-fets.js'

const MAX_AVATARS = 3

const AVATAR_TONES = [
  'bg-badger-100 text-badger-700',
  'bg-orange-100 text-orange-800',
  'bg-green-100 text-green-800',
]

// Covers the tile so the grid row keeps its height; the list scrolls inside it.
const PANEL_CLASS =
  'absolute inset-0 z-20 flex flex-col rounded-2xl border-2 border-badger-500 bg-orange-50 p-3 shadow-lg'

const CLOSE_BUTTON_CLASS =
  'flex h-8 w-8 shrink-0 cursor-pointer items-center justify-center rounded-full text-gray-600 hover:bg-badger-100 hover:text-badger-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500'

const MENU_ROW_CLASS =
  'flex w-full cursor-pointer flex-col items-start gap-2 rounded-xl border border-badger-100 bg-white px-3 py-2.5 text-left hover:border-badger-300 hover:bg-badger-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500'

function Avatars({ items }) {
  const shown = items.slice(0, MAX_AVATARS)
  const extra = items.length - shown.length

  return (
    <div className="mt-4 flex -space-x-1">
      {shown.map(function renderAvatar(item, index) {
        return (
          <InitialsAvatar
            key={item.reviewId}
            title={item.name}
            text={item.initials}
            tone={AVATAR_TONES[index % AVATAR_TONES.length]}
            className="ring-2 ring-orange-50"
          />
        )
      })}
      {extra > 0 ? <InitialsAvatar text={`+${extra}`} tone="bg-gray-100 text-gray-700" className="ring-2 ring-orange-50" /> : null}
    </div>
  )
}

function ServedFetPanel({ items, onOpen, onClose }) {
  return (
    <div className={PANEL_CLASS}>
      <div className="flex items-center justify-between gap-3 pb-2 pl-3">
        <p className="text-sm font-semibold text-badger-800">FETs you serve on</p>
        <button type="button" onClick={onClose} aria-label="Close FET list" autoFocus className={CLOSE_BUTTON_CLASS}>
          <CrossIcon className="h-4 w-4" />
        </button>
      </div>
      <ServedFetList items={items} onOpen={onOpen} />
    </div>
  )
}

function ServedFetList({ items, onOpen }) {
  return (
    <ul className="grid min-h-0 flex-1 content-start gap-2 overflow-y-auto">
      {items.map(function renderRow(item) {
        return (
          <li key={item.reviewId}>
            <button type="button" onClick={() => onOpen(item)} className={MENU_ROW_CLASS}>
              <span className="min-w-0">
                <span className="block text-sm font-semibold text-badger-800">{item.name || 'Faculty member'}</span>
                {item.reviewLabel ? <span className="block text-xs text-gray-600">{item.reviewLabel}</span> : null}
                <span className="block text-xs text-gray-600">Your role: {item.roleLabel}</span>
              </span>
              {item.dueDate ? (
                <DueStamp
                  value={item.dueDate}
                  isOverdue={item.isDueOverdue}
                  size="sm"
                  as="span"
                  className="shrink-0 whitespace-nowrap"
                />
              ) : (
                <span className="shrink-0 text-xs font-medium text-gray-500">No open tasks</span>
              )}
            </button>
          </li>
        )
      })}
    </ul>
  )
}

function FetsServedCard({ facultyId }) {
  const { items, nextDue, isNextDueOverdue, isLoading, open } = useServedFets(facultyId)
  const [isOpen, setIsOpen] = useState(false)
  const wrapperRef = useRef(null)

  const tileRef = useRef(null)

  useCloseOnOutside(wrapperRef, isOpen, () => setIsOpen(false))

  if (isLoading || items.length === 0) {
    return null
  }

  const hasChoice = items.length > 1

  function handleClick() {
    if (hasChoice) {
      setIsOpen(true)
      return
    }

    open(items[0])
  }

  function handleClose() {
    setIsOpen(false)
    tileRef.current?.focus()
  }

  return (
    <div ref={wrapperRef} className="relative h-full">
      <button
        ref={tileRef}
        type="button"
        onClick={handleClick}
        aria-expanded={hasChoice ? isOpen : undefined}
        aria-haspopup={hasChoice ? 'true' : undefined}
        className={`${HOVER_CARD_CLASS} ${FET_TILE_TONE_CLASS} h-full w-full rounded-2xl p-6 duration-200 ${isOpen ? 'invisible' : ''}`}
      >
        <p className="flex items-center gap-2 text-xl font-semibold text-badger-800">
          FETs you serve on
          <span className="inline-flex h-6 min-w-6 items-center justify-center rounded-full bg-orange-500 px-1.5 text-xs font-semibold text-white">
            {items.length}
          </span>
        </p>
        <p className="mt-2 text-sm text-gray-600">Click to go to your FET tasks</p>
        {nextDue ? (
          <DueStamp value={nextDue} label="Next step" isOverdue={isNextDueOverdue} as="span" className="mt-2 inline-block" />
        ) : null}
        <Avatars items={items} />
      </button>
      {hasChoice && isOpen ? <ServedFetPanel items={items} onOpen={open} onClose={handleClose} /> : null}
    </div>
  )
}

export default FetsServedCard
