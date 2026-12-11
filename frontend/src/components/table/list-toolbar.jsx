import FilterToggleToolbar from './filter-toggle-toolbar.jsx'
import ToolbarFilterList from './toolbar-filter-list.jsx'
import { CLEAR_LINK } from '../button-styles.js'

const CENTER_ROW_CLASS = 'flex flex-wrap items-center justify-between gap-2'

const BOTTOM_ROW_CLASS = 'flex flex-wrap items-end justify-between gap-3'

const FILTER_ROW_CLASS = 'flex flex-wrap items-center justify-end gap-2'

// Keeps the filters right-aligned when a long title pushes them onto their own line.
const OUTER_FILTER_ROW_CLASS = `ml-auto ${FILTER_ROW_CLASS}`

function joinClasses(base, extra) {
  return extra ? `${base} ${extra}` : base
}

function ToolbarExtras({ className, titleExtra, belowFiltersExtra }) {
  if (!className) {
    return <>{titleExtra}{belowFiltersExtra}</>
  }

  return titleExtra || belowFiltersExtra ? <div className={className}>{titleExtra}{belowFiltersExtra}</div> : null
}

function ListToolbar({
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
  isBottomAligned = false,
  isGroupedFilters = false,
  className,
  filterRowClassName,
  extraClassName,
}) {
  if (filterToggle) {
    return (
      <FilterToggleToolbar
        heading={heading}
        filters={filters}
        filterProps={filterProps}
        searchId={searchId}
        filterToggle={filterToggle}
        titleExtra={titleExtra}
        belowFiltersExtra={belowFiltersExtra}
        hasActiveFilters={hasActiveFilters}
        onClearFilters={onClearFilters}
        scopeTabs={scopeTabs}
      />
    )
  }

  const filterList = <ToolbarFilterList filters={filters} searchId={searchId} filterProps={filterProps} />

  const row = (
    <div className={joinClasses(isBottomAligned ? BOTTOM_ROW_CLASS : CENTER_ROW_CLASS, className)}>
      {heading}

      <div className={joinClasses(OUTER_FILTER_ROW_CLASS, filterRowClassName)}>
        {isGroupedFilters ? <div className={FILTER_ROW_CLASS}>{filterList}</div> : filterList}
        {hasActiveFilters ? (
          <button type="button" onClick={onClearFilters} className={CLEAR_LINK}>Clear filters</button>
        ) : null}
        <ToolbarExtras className={extraClassName} titleExtra={titleExtra} belowFiltersExtra={belowFiltersExtra} />
      </div>
    </div>
  )

  if (!scopeTabs) {
    return row
  }

  return (
    <div className="grid gap-3">
      {row}
      {scopeTabs}
    </div>
  )
}

export default ListToolbar
