import hasFilterChoices from '../../lib/table/has-filter-choices.js'
import FilterList from './toolbar-filter-list.jsx'
import { CLEAR_LINK, SMALL_SECONDARY_BUTTON } from '../button-styles.js'

// On wide screens the row never wraps: the search box shrinks to fit instead of pushing buttons down.
// ml-auto keeps it right-aligned when a long title pushes it onto its own line.
const FILTER_ROW_CLASS =
  'ml-auto flex min-w-0 flex-wrap items-center justify-end gap-2 lg:flex-nowrap [&>div]:min-w-0 [&>div:has(select)]:shrink-0 [&_select]:w-32 [&_input]:max-w-full'

// Opened filters sit in a tinted strip of their own, all the same width, wrapping when space runs out.
const OPEN_FILTERS_CLASS = 'flex flex-wrap items-center gap-2 rounded-xl bg-badger-50 px-3 py-2 [&_select]:w-44'
const OPEN_FILTERS_LABEL_CLASS = 'mr-1 text-xs font-semibold uppercase tracking-wide text-badger-700'

// On wide screens the title and filters share one row; the search box shrinks before anything wraps.
const HEADER_ROW_CLASS = 'flex flex-wrap items-center justify-between gap-2 lg:flex-nowrap'

const HEADING_CLASS = 'shrink-0 whitespace-nowrap'

// The title row holds the search box, any pinned filters and the buttons. Opened filters drop to a row of
// their own below it. A filter marked isPinned is always shown on the title row, never behind the toggle.
function FilterToggleToolbar({
  heading,
  filters,
  filterProps,
  searchId,
  filterToggle,
  titleExtra,
  belowFiltersExtra,
  hasActiveFilters = false,
  onClearFilters,
  scopeTabs,
}) {
  const searchFilters = filters.filter((filter) => filter.type === 'search')
  const pinnedFilters = filters.filter((filter) => filter.isPinned && hasFilterChoices(filter, filterProps))
  const hiddenFilters = filters.filter((filter) => (
    filter.type !== 'search' && filter.type !== 'scope' && !filter.isPinned && hasFilterChoices(filter, filterProps)
  ))
  const isOpen = filterToggle.isOpen && hiddenFilters.length > 0
  const extra = titleExtra ? <div className="flex shrink-0 items-center gap-2">{titleExtra}</div> : null
  const below = belowFiltersExtra ? <div className="flex shrink-0 items-center gap-2">{belowFiltersExtra}</div> : null

  return (
    <div className="grid gap-3">
      <div className={HEADER_ROW_CLASS}>
        <div className={HEADING_CLASS}>{heading}</div>

        <div className={FILTER_ROW_CLASS}>
          <FilterList filters={searchFilters} searchId={searchId} filterProps={filterProps} />
          <FilterList filters={pinnedFilters} searchId={searchId} filterProps={filterProps} />
          {hiddenFilters.length > 0 ? (
            <button type="button" onClick={filterToggle.onToggle} aria-expanded={isOpen} className={SMALL_SECONDARY_BUTTON}>
              {isOpen ? 'Hide Filters' : 'Show Filters'}
            </button>
          ) : null}
          {hasActiveFilters && onClearFilters ? (
            <button type="button" onClick={onClearFilters} className={CLEAR_LINK}>Clear filters</button>
          ) : null}
          {extra}
          {below}
        </div>
      </div>

      {isOpen ? (
        <div className={OPEN_FILTERS_CLASS}>
          <span className={OPEN_FILTERS_LABEL_CLASS}>Filter by</span>
          <FilterList filters={hiddenFilters} searchId={searchId} filterProps={filterProps} />
        </div>
      ) : null}
      {scopeTabs}
    </div>
  )
}

export default FilterToggleToolbar
