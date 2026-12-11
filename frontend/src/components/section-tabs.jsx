const DETAIL_TAB_CLASS =
  'ml-1 flex items-center border-b-2 transition-colors'

const COUNT_CLASS = 'shrink-0 rounded-full bg-orange-100 px-1.5 py-0.5 text-[0.625rem] font-semibold leading-none text-orange-800'

function TabCount({ count }) {
  if (count === undefined || count === null) {
    return null
  }

  return <span className={COUNT_CLASS} aria-label={`${count} needed`}>{count}</span>
}

function CloseIcon() {
  return (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="2" className="h-3 w-3" aria-hidden="true">
      <path d="M4 4l8 8M12 4l-8 8" strokeLinecap="round" />
    </svg>
  )
}

// Tabs opened by clicking a person get a gold underline so they read as open records, not table sections.
function DetailTab({ tab, isActive, onSelect, onClose }) {
  const name = tab.name ?? 'Record'

  return (
    <li className={`${DETAIL_TAB_CLASS} ${isActive ? 'border-orange-500' : 'border-orange-200 hover:border-orange-400'}`}>
      <button
        type="button"
        aria-current={isActive ? 'page' : undefined}
        onClick={() => onSelect(tab.id)}
        className={`cursor-pointer py-2 pl-3 pr-1 text-xs font-semibold ${
          isActive ? 'text-badger-800' : 'text-badger-500 hover:text-badger-700'
        }`}
      >
        {name}
      </button>

      <button
        type="button"
        aria-label={`Close ${name}`}
        onClick={() => onClose(tab.id)}
        className="cursor-pointer px-1.5 py-2 text-gray-400 hover:text-orange-600"
      >
        <CloseIcon />
      </button>
    </li>
  )
}

function SectionTabs({
  tabs,
  activeId,
  onChange,
  detailTabs = [],
  activeDetailId,
  onDetailChange,
  onDetailClose,
  trailing,
}) {
  return (
    <nav aria-label="Table sections" className="flex flex-wrap items-end justify-between gap-2 border-b border-badger-200">
      <ul className="flex flex-wrap gap-1">
        {tabs.map((tab) => {
          // A section tab is only active when no detail tab is active.
          const isActive = !activeDetailId && activeId === tab.id

          return (
            <li key={tab.id}>
              <button
                type="button"
                aria-current={isActive ? 'page' : undefined}
                title={tab.title}
                onClick={() => onChange(tab.id)}
                className={`flex cursor-pointer items-center gap-1.5 border-b-2 px-3 py-2 text-xs font-semibold transition-colors ${
                  isActive
                    ? 'border-badger-600 text-badger-700'
                    : 'border-transparent text-gray-400 hover:text-badger-700'
                }`}
              >
                {tab.label}
                <TabCount count={tab.count} />
              </button>
            </li>
          )
        })}

        {detailTabs.map((tab) => (
          <DetailTab
            key={`detail-${tab.id}`}
            tab={tab}
            isActive={activeDetailId === tab.id}
            onSelect={onDetailChange}
            onClose={onDetailClose}
          />
        ))}
      </ul>

      {trailing ? <div className="pb-1.5">{trailing}</div> : null}
    </nav>
  )
}

export default SectionTabs