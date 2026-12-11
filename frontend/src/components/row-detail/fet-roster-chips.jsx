import { Fragment } from 'react'
import fetRoster from '../../lib/table/fet-roster.js'
import Pill from '../pill.jsx'

function FetRosterChips({ row }) {
  const roster = fetRoster(row)

  return (
    <div className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1">
      <span className="text-sm text-gray-500">FET:</span>

      {roster.length === 0 ? (
        <span className="text-sm text-gray-400">No FET assigned</span>
      ) : roster.map((person, index) => (
        <Fragment key={`${person.isLead ? 'lead' : 'member'}-${person.name}`}>
          {index > 0 ? <span className="text-gray-300" aria-hidden="true">&middot;</span> : null}
          <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-gray-800">
            {person.name}
            {person.isLead ? <Pill tone="blue">Lead</Pill> : null}
          </span>
        </Fragment>
      ))}
    </div>
  )
}

export default FetRosterChips
