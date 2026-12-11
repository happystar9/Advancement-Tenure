import { useMemo, useRef, useState } from 'react'
import useCloseOnOutside from '../hooks/use-close-on-outside.js'
import useMasqueradeOptions from '../hooks/login/use-masquerade-options.js'
import useRecentMasquerades from '../hooks/masquerade/use-recent-masquerades.js'
import MasqueradePanel from './masquerade/masquerade-panel.jsx'
import { masqueradePeople } from '../lib/masquerade/masquerade-people.js'

function ChevronIcon({ isOpen }) {
  return (
    <svg viewBox="0 0 16 16" className={`h-3.5 w-3.5 transition-transform ${isOpen ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M4 6l4 4 4-4" />
    </svg>
  )
}

// Recent people are shown with their current details when they are still in the list.
function currentRecent(recent, entries) {
  return recent.map((item) => entries.find((entry) => entry.key === item.key) ?? item)
}

const BUTTON_CLASS = {
  default: 'rounded-lg border border-badger-500 bg-badger-800 px-3 py-2 text-sm font-medium text-white hover:border-orange-400',
  compact: 'rounded-lg bg-badger-800 px-3 py-1.5 text-xs font-semibold text-white uppercase',
}

// isCompact matches the small Return to Admin button in the masquerade banner.
function Masquerade({ onChoose, isCompact = false }) {
  const [isOpen, setIsOpen] = useState(false)
  const { people, teams, isLoading } = useMasqueradeOptions(isOpen)
  const { recent, remember } = useRecentMasquerades()
  const ref = useRef(null)
  const entries = useMemo(() => masqueradePeople(people, teams), [people, teams])

  useCloseOnOutside(ref, isOpen, () => setIsOpen(false))

  function choose(entry) {
    remember(entry)
    setIsOpen(false)
    onChoose(entry)
  }

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        aria-expanded={isOpen}
        className={`inline-flex cursor-pointer items-center gap-1.5 ${BUTTON_CLASS[isCompact ? 'compact' : 'default']}`}
      >
        Masquerade
        <ChevronIcon isOpen={isOpen} />
      </button>
      {isOpen ? (
        <section
          aria-labelledby="masquerade-title"
          className="absolute top-full right-0 z-50 mt-2 w-[min(26rem,calc(100vw-2rem))] rounded-2xl bg-white p-5 text-left normal-case shadow-xl ring-1 ring-badger-200"
        >
          <h2 id="masquerade-title" className="text-xl font-bold text-badger-900">Masquerade</h2>
          <p className="mt-1 text-sm text-gray-500">Pick a person to see the site as them.</p>
          <MasqueradePanel
            entries={entries}
            recent={currentRecent(recent, entries)}
            isLoading={isLoading}
            onChoose={choose}
          />
        </section>
      ) : null}
    </div>
  )
}

export default Masquerade
