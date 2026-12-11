import fetRoster from '../../lib/table/fet-roster.js'
import Pill from '../pill.jsx'

function FetRosterCell({ row }) {
  const roster = fetRoster(row)

  if (roster.length === 0) {
    return <span className="text-gray-400">No FET assigned</span>
  }

  return (
    <ul className="flex flex-col gap-1">
      {roster.map((person) => (
        <li key={`${person.isLead ? 'lead' : 'member'}-${person.name}`} className="flex items-center gap-2">
          <span className="min-w-0 break-words whitespace-normal">{person.name}</span>
          {person.isLead ? <Pill tone="blue" className="shrink-0">Lead</Pill> : null}
        </li>
      ))}
    </ul>
  )
}

export default FetRosterCell
