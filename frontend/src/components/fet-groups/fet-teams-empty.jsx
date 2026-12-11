import { SMALL_PRIMARY_BUTTON, SMALL_SECONDARY_BUTTON } from '../button-styles.js'

const PANEL_CLASS =
  'mt-6 flex flex-col items-center rounded-2xl border border-dashed border-badger-200 px-6 py-10 text-center'

const ICON_CLASS = 'size-10 text-badger-300'

function TeamIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className={ICON_CLASS} aria-hidden="true">
      <circle cx="9" cy="8" r="3" />
      <path d="M3.5 19a5.5 5.5 0 0 1 11 0" strokeLinecap="round" />
      <circle cx="17" cy="9" r="2.25" />
      <path d="M16 14.2a4.5 4.5 0 0 1 5 4.8" strokeLinecap="round" />
    </svg>
  )
}

function FilterIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className={ICON_CLASS} aria-hidden="true">
      <path d="M4 5h16l-6 7.5V19l-4-2v-4.5L4 5Z" strokeLinejoin="round" />
    </svg>
  )
}

function AlertIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className={ICON_CLASS} aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7.5v5.5M12 16.5v.01" strokeLinecap="round" />
    </svg>
  )
}

function emptyVariant({ hasError, hasActiveFilters }) {
  if (hasError) {
    return 'error'
  }

  return hasActiveFilters ? 'filtered' : 'none'
}

function FetTeamsEmpty({ hasError = false, hasActiveFilters = false, onClearFilters, title, message, action }) {
  const variant = emptyVariant({ hasError, hasActiveFilters })

  if (variant === 'error') {
    return (
      <div role="alert" className={PANEL_CLASS}>
        <AlertIcon />
        <h3 className="mt-3 text-base font-bold text-badger-800">Could not load this list</h3>
        <p className="mt-1 max-w-sm text-sm text-gray-500">Try refreshing the page.</p>
      </div>
    )
  }

  if (variant === 'filtered') {
    return (
      <div className={PANEL_CLASS}>
        <FilterIcon />
        <h3 className="mt-3 text-base font-bold text-badger-800">No matches</h3>
        <p className="mt-1 max-w-sm text-sm text-gray-500">No teams match these filters.</p>
        {onClearFilters ? (
          <button type="button" onClick={onClearFilters} className={`${SMALL_SECONDARY_BUTTON} mt-4`}>Clear filters</button>
        ) : null}
      </div>
    )
  }

  return (
    <div className={PANEL_CLASS}>
      <TeamIcon />
      <h3 className="mt-3 text-base font-bold text-badger-800">{title}</h3>
      {message ? <p className="mt-1 max-w-sm text-sm text-gray-500">{message}</p> : null}
      {action ? (
        <button type="button" onClick={action.onClick} className={`${SMALL_PRIMARY_BUTTON} mt-4`}>{action.label}</button>
      ) : null}
    </div>
  )
}

export default FetTeamsEmpty
