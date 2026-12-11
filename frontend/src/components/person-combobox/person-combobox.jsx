import { useMemo, useRef, useState } from 'react'
import useCloseOnOutside from '../../hooks/use-close-on-outside.js'
import { groupOptions, matchesPerson } from '../../lib/person-combobox/option-groups.js'

const FILTER =
  'rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-sm text-gray-800 outline-none focus:border-orange-500'

// Under a heading a row is just the name; the heading already says where they are.
function ungroupedLabel(person) {
  return [person.name, person.department].filter(Boolean).join(' · ')
}

function selectedText(person) {
  return [person.name, person.division, person.department].filter(Boolean).join(' · ')
}

function SearchIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400"
      aria-hidden="true"
    >
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-3.5-3.5" />
    </svg>
  )
}

// Each heading is fixed height so the department heading can stick right under the division heading. Headings are
// nested in their own group, so they scroll away with it instead of piling up.
const GROUP_HEADING =
  'sticky top-0 z-[2] flex h-8 items-end border-b border-badger-100 bg-white px-2.5 pb-1 text-[11px] font-semibold uppercase tracking-wide text-gray-500'
const SECTION_HEADING =
  'sticky top-8 z-[1] flex h-8 items-center bg-white px-2.5 pl-4 text-xs font-semibold text-badger-800'

function Heading({ label, className }) {
  return (
    <div role="presentation" className={className}>
      <span className="min-w-0 truncate">{label}</span>
    </div>
  )
}

function OptionButton({ person, label, indentClass, isActive, renderMeta, onPick }) {
  return (
    <li role="option" aria-selected={isActive}>
      <button
        type="button"
        onMouseDown={(event) => event.preventDefault()}
        onClick={() => onPick(person)}
        className={`w-full cursor-pointer px-2.5 py-1.5 ${indentClass} text-left text-sm hover:bg-badger-50 ${
          isActive ? 'bg-badger-50 font-medium text-badger-800' : 'text-gray-800'
        }`}
      >
        <span className="flex items-center justify-between gap-3">
          <span className="min-w-0 truncate">{label}</span>
          {renderMeta ? renderMeta(person) : null}
        </span>
      </button>
    </li>
  )
}

function OptionItems({ matches, valueId, groupFor, subgroupFor, renderMeta, onPick }) {
  function option(person, label, indentClass = '') {
    return (
      <OptionButton
        key={person.id}
        person={person}
        label={label}
        indentClass={indentClass}
        isActive={String(person.id) === String(valueId)}
        renderMeta={renderMeta}
        onPick={onPick}
      />
    )
  }

  return groupOptions(matches, groupFor, subgroupFor).map((group) => {
    if (!group.label) {
      return group.people.map((person) => option(person, ungroupedLabel(person)))
    }

    return (
      <li key={group.key} role="presentation">
        <Heading label={group.label} className={GROUP_HEADING} />
        <ul role="group" aria-label={group.label}>
          {group.people.map((person) => option(person, person.name))}
          {group.sections.map((section) => (
            <li key={section.key} role="presentation">
              <Heading label={section.label} className={SECTION_HEADING} />
              <ul role="group" aria-label={section.label}>
                {section.people.map((person) => option(person, person.name, 'pl-6'))}
              </ul>
            </li>
          ))}
        </ul>
      </li>
    )
  })
}

function PersonCombobox({
  options,
  valueId,
  onChange,
  isDisabled,
  listFooter = null,
  inputId = 'fet-create-faculty-search',
  placeholder = 'Type a name or department to search',
  renderMeta = null,
  groupFor = null,
  subgroupFor = null,
  emptyText = 'No matching faculty.',
  listHeightClass = 'max-h-44',
  shouldAutoFocus = false,
}) {
  const listId = `${inputId}-list`
  const selected = options.find((person) => String(person.id) === String(valueId)) ?? null
  const selectedLabel = selected ? selectedText(selected) : ''
  const [draft, setDraft] = useState('')
  const [isOpen, setIsOpen] = useState(false)
  const comboRef = useRef(null)
  const query = draft || selectedLabel
  const filterText = selected && query === selectedLabel ? '' : query
  const matches = useMemo(
    () => options.filter((person) => matchesPerson(person, filterText)),
    [options, filterText],
  )

  useCloseOnOutside(comboRef, isOpen, () => setIsOpen(false))

  function pick(person) {
    onChange(String(person.id))
    setDraft('')
    setIsOpen(false)
  }

  if (isDisabled) {
    return (
      <input
        className={`${FILTER} w-full bg-badger-50 text-gray-600`}
        value={selectedLabel || query}
        readOnly
        disabled
      />
    )
  }

  return (
    <div ref={comboRef} className="relative">
      <input
        id={inputId}
        role="combobox"
        aria-expanded={isOpen}
        aria-controls={listId}
        aria-autocomplete="list"
        type="text"
        value={query}
        onChange={(event) => {
          const next = event.target.value
          setDraft(next)
          setIsOpen(true)

          if (!selected || next !== selectedLabel) {
            onChange('')
          }
        }}
        onFocus={() => setIsOpen(true)}
        onClick={() => setIsOpen(true)}
        placeholder={placeholder}
        autoFocus={shouldAutoFocus}
        autoComplete="off"
        className={`${FILTER} w-full pl-8 pr-8`}
      />
      <SearchIcon />
      {isOpen ? (
        <ul
          id={listId}
          role="listbox"
          className={`absolute z-10 mt-1 ${listHeightClass} w-full overflow-y-auto rounded-lg border border-badger-200 bg-white shadow-lg ${
            groupFor ? 'pb-1' : 'py-1'
          }`}
        >
          {matches.length === 0 ? (
            <li className="px-2.5 py-2 text-[11px] text-gray-500">{emptyText}</li>
          ) : (
            <OptionItems
              matches={matches}
              valueId={valueId}
              groupFor={groupFor}
              subgroupFor={subgroupFor}
              renderMeta={renderMeta}
              onPick={pick}
            />
          )}
          {listFooter ? <li role="presentation">{listFooter}</li> : null}
        </ul>
      ) : null}
    </div>
  )
}

export default PersonCombobox
