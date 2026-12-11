import FetSeatCard from './fet-seat-card.jsx'
import { departmentHeading } from '../../lib/fet-create/faculty-groups.js'
import { PlusIcon } from './fet-icons.jsx'
import { filledRequiredSeats, memberGroup, seatOptions } from '../../lib/fet-create/fet-seats.js'

function FetTeamSeats({ pool, candidate, seats, rosterIds, onSeatChange, onExtraChange, onAddExtra, onRemoveExtra }) {
  function optionsFor(seatKind, ownValue) {
    return seatOptions({ pool, seats, candidate, seatKind, ownValue })
  }

  function groupFor(person) {
    return memberGroup(person, candidate)
  }

  return (
    <section aria-labelledby="fet-team-heading" className="grid gap-3">
      <div className="flex items-baseline justify-between gap-2">
        <h2 id="fet-team-heading" className="text-base font-semibold text-badger-800">Team</h2>
        <span className="text-xs font-semibold text-gray-500">
          {filledRequiredSeats(seats)} of 3 main seats filled
        </span>
      </div>

      <FetSeatCard
        rosterIds={rosterIds}
        groupFor={groupFor}
        subgroupFor={departmentHeading}
        inputId="fet-seat-lead"
        number={1}
        label="Lead"
        hint="tenured, same division"
        options={optionsFor('lead', seats.leadId)}
        value={seats.leadId}
        onChange={(id) => onSeatChange('leadId', id)}
      />

      <FetSeatCard
        rosterIds={rosterIds}
        groupFor={groupFor}
        subgroupFor={departmentHeading}
        inputId="fet-seat-division"
        number={2}
        label="Member from the same division"
        hint={candidate?.division || 'select a faculty member first'}
        options={optionsFor('division', seats.divisionId)}
        value={seats.divisionId}
        onChange={(id) => onSeatChange('divisionId', id)}
      />

      <FetSeatCard
        rosterIds={rosterIds}
        groupFor={groupFor}
        subgroupFor={departmentHeading}
        inputId="fet-seat-outside"
        number={3}
        label="Member from outside the division"
        hint={candidate?.division ? `not ${candidate.division}` : 'any other division'}
        options={optionsFor('outside', seats.outsideId)}
        value={seats.outsideId}
        onChange={(id) => onSeatChange('outsideId', id)}
      />

      {seats.extraIds.map((id, index) => (
        <FetSeatCard
          rosterIds={rosterIds}
          groupFor={groupFor}
          subgroupFor={departmentHeading}
          key={`extra-${index}`}
          inputId={`fet-seat-extra-${index}`}
          label="Additional member"
          hint="any division"
          options={optionsFor('extra', id)}
          value={id}
          onChange={(nextId) => onExtraChange(index, nextId)}
          onRemove={() => onRemoveExtra(index)}
        />
      ))}

      <button
        type="button"
        onClick={onAddExtra}
        className="inline-flex w-fit cursor-pointer items-center gap-2 rounded-xl border border-dashed border-badger-300 bg-white px-4 py-2 text-sm font-semibold text-badger-700 hover:bg-badger-50"
      >
        <PlusIcon />
        Add another member
      </button>
    </section>
  )
}

export default FetTeamSeats
