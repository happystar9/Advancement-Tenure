import { STEP_TONE_CLASS } from '../landing/review-flow-styles.js'
import { ArrowRightIcon, CARD_CLASS, PersonIcon, StatusIcon } from './admin-step-card.jsx'
import { leadName } from '../../lib/table/fet-roster.js'

function memberLabel(count) {
  return count === 1 ? '1 FET member' : `${count} FET members`
}

function cardTone(isDone) {
  if (isDone) {
    return `${STEP_TONE_CLASS.done} shadow-sm hover:border-green-300`
  }

  return 'border-badger-300 bg-white text-badger-800 shadow-sm hover:border-badger-500'
}

function fetStatus(team, isDone) {
  if (isDone) {
    return 'Packet sent to A&T'
  }

  return team.endedEarlyAt ? 'Review ended early' : 'FET review in progress'
}

// Steps 1-6 in one tile; it opens the full FET progress for this review.
function AdminFetCard({ team, onOpen }) {
  const isDone = Boolean(team.isFetForward)
  const lead = leadName(team)
  const memberCount = team.roster?.length ?? 0

  return (
    <button
      type="button"
      onClick={onOpen}
      className={`${CARD_CLASS} cursor-pointer transition-colors hover:shadow-md ${cardTone(isDone)}`}
    >
      <span className="block pr-10 text-sm font-semibold leading-snug">FET Progress</span>
      <span className="absolute top-3 right-4 text-xl font-bold leading-none">
        <span className="sr-only">Steps </span>1-6
      </span>
      <span className="mt-2 flex items-center gap-2 text-xs">
        <PersonIcon />
        <span>{lead ? `Lead: ${lead}` : 'No FET lead yet'}</span>
      </span>
      {memberCount > 0 ? <span className="mt-1 block pl-6 text-xs text-gray-600">{memberLabel(memberCount)}</span> : null}
      <span className={`mt-2 flex items-start gap-2 text-xs font-medium ${isDone ? 'text-green-700' : 'text-amber-700'}`}>
        <StatusIcon isDone={isDone} />
        <span>{fetStatus(team, isDone)}</span>
      </span>
      <span className="mt-auto flex items-center gap-1.5 pt-3 text-xs font-semibold text-badger-700">
        View FET progress
        <ArrowRightIcon />
      </span>
    </button>
  )
}

export default AdminFetCard
