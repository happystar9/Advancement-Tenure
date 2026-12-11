import ConfiguredScopeFilter from './filters/configured-scope-filter.jsx'
import ListToolbar from './list-toolbar.jsx'

function TableToolbar({
  title,
  filters,
  search,
  onSearchChange,
  scope,
  onScopeChange,
  year,
  onYearChange,
  years,
  allCount,
  needsActionCount,
  currentCount,
  finishedCount,
  selectValues,
  selectOptions,
  onSelectChange,
  searchId,
  titleExtra,
}) {
  const scopeFilter = filters.find((filter) => filter.type === 'scope')
  const toolbarFilters = filters.filter((filter) => filter.type !== 'scope')
  const filterProps = { search, onSearchChange, year, onYearChange, years, selectValues, selectOptions, onSelectChange }
  const hasTitleRow = Boolean(title || titleExtra)

  if (!scopeFilter) {
    return (
      <ListToolbar
        heading={title ? <h3 className="text-sm font-semibold text-badger-800">{title}</h3> : <span />}
        filters={toolbarFilters}
        filterProps={filterProps}
        searchId={searchId}
        titleExtra={titleExtra}
        isGroupedFilters
      />
    )
  }

  return (
    <div>
      {hasTitleRow ? (
        <div className="flex flex-wrap items-center justify-between gap-2">
          {title ? <h3 className="text-sm font-semibold text-badger-800">{title}</h3> : null}
          {titleExtra}
        </div>
      ) : null}

      <ListToolbar
        heading={(
          <ConfiguredScopeFilter
            filter={scopeFilter}
            scope={scope}
            onScopeChange={onScopeChange}
            allCount={allCount}
            needsActionCount={needsActionCount}
            currentCount={currentCount}
            finishedCount={finishedCount}
          />
        )}
        filters={toolbarFilters}
        filterProps={filterProps}
        searchId={searchId}
        className={hasTitleRow ? 'mt-3' : undefined}
      />
    </div>
  )
}

export default TableToolbar
