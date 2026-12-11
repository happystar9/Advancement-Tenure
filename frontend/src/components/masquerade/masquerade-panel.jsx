import { useMemo } from 'react'
import PersonCombobox from '../person-combobox/person-combobox.jsx'
import { fetBadge, groupPeople } from '../../lib/masquerade/masquerade-people.js'
import InitialsAvatar from '../initials-avatar.jsx'

const INPUT_ID = 'masquerade-search'

// Divisions in order, with deans and anyone without a department first, then each department.
function masqueradeOptions(entries) {
  return groupPeople(entries)
    .flatMap((group) => [...group.people, ...group.sections.flatMap((section) => section.people)])
    .map((entry) => ({ ...entry, id: entry.key, name: entry.label, division: entry.group }))
}

function divisionOf(person) {
  return person.division
}

function departmentOf(person) {
  return person.department
}

// On a FET reads blue; not on one reads grey.
function badgeClass(badge) {
  return badge.isOnFet ? 'bg-badger-700 text-white' : 'border border-gray-200 bg-gray-50 text-gray-600'
}

function PersonMeta({ person }) {
  const badge = fetBadge(person.fetCount)

  return (
    <span className="flex shrink-0 items-center gap-2">
      {person.roleLabel ? <span className="text-xs text-gray-500">{person.roleLabel}</span> : null}
      {badge ? (
        <span className={`rounded-full px-2 py-0.5 text-[11px] font-semibold ${badgeClass(badge)}`}>{badge.label}</span>
      ) : null}
    </span>
  )
}

function RecentPeople({ recent, onChoose }) {
  if (recent.length === 0) {
    return null
  }

  return (
    <div className="mt-4 border-t border-badger-100 pt-4">
      <h3 className="text-[11px] font-semibold uppercase tracking-wide text-gray-500">Recently viewed</h3>
      <ul className="mt-2 flex flex-wrap gap-2">
        {recent.map((item) => (
          <li key={item.key}>
            <button
              type="button"
              onClick={() => onChoose(item)}
              className="inline-flex cursor-pointer items-center gap-2 rounded-full border border-badger-200 bg-white py-1 pr-3 pl-1 text-sm text-badger-800"
            >
              <InitialsAvatar name={item.label} size="sm" isDecorative />
              {item.label}
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}

function MasqueradePanel({ entries, recent, isLoading, onChoose }) {
  const options = useMemo(() => masqueradeOptions(entries), [entries])

  // Typing clears the pick with an empty id; only a real pick starts a masquerade.
  function handleChange(key) {
    const entry = entries.find((item) => item.key === key)

    if (entry) {
      onChoose(entry)
    }
  }

  return (
    <div className="mt-4">
      <label htmlFor={INPUT_ID} className="mb-1.5 block text-xs font-semibold text-badger-800">Search people</label>
      <PersonCombobox
        inputId={INPUT_ID}
        options={options}
        valueId=""
        onChange={handleChange}
        placeholder="Type a name, role, department, or division"
        groupFor={divisionOf}
        subgroupFor={departmentOf}
        renderMeta={(person) => <PersonMeta person={person} />}
        emptyText={isLoading ? 'Loading people...' : 'No one matches.'}
        listHeightClass="max-h-72"
        shouldAutoFocus
      />
      <RecentPeople recent={recent} onChoose={onChoose} />
    </div>
  )
}

export default MasqueradePanel
