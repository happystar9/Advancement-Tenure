import { useState } from 'react'
import AdvancementEligibilityCard from './advancement-eligibility-card.jsx'
import RankIcon from './rank-icon.jsx'
import useAdvancementPreference from '../../hooks/dossier/use-advancement-preference.js'

function AdvancementRankPopover({ facultyId, rank }) {
  const { preference } = useAdvancementPreference(facultyId)
  const [isOpen, setIsOpen] = useState(false)
  const data = preference.data

  if (!data?.isHighestRank) {
    return null
  }

  return (
    <div className="relative ml-auto">
      <button
        type="button"
        onClick={() => setIsOpen((open) => !open)}
        aria-expanded={isOpen}
        className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-badger-200 bg-white px-3 py-2 text-sm font-semibold text-badger-700 hover:bg-badger-50"
      >
        <RankIcon />
        {data.currentRankLabel || rank}
      </button>
      {isOpen ? (
        <div className="absolute right-0 top-full z-20 mt-2 w-80 rounded-2xl shadow-lg">
          <AdvancementEligibilityCard facultyId={facultyId} rank={rank} />
        </div>
      ) : null}
    </div>
  )
}

export default AdvancementRankPopover
