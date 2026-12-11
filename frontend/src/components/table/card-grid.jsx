import FacultyCard from './faculty-card.jsx'
import ScopeTabs from './filters/scope-tabs.jsx'
import ListToolbar from './list-toolbar.jsx'
import TableHeading from './table-heading.jsx'
import { emptyMessage } from './table-setup.js'

const LOADING_CARDS = [0, 1, 2, 3]

const WITH_EXTRA_CLASS = 'grow [&_select]:max-w-44'

function LoadingCards() {
  return LOADING_CARDS.map((index) => (
    <div key={index} className="h-40 animate-pulse rounded-2xl border-2 border-badger-100 bg-badger-50/60" />
  ))
}

function CardGrid({
  title,
  subtitle,
  columns,
  rows,
  filters = [],
  search,
  onSearchChange,
  year,
  onYearChange,
  years = [],
  selectValues = {},
  selectOptions = {},
  onSelectChange,
  scope,
  onScopeChange,
  allCount = 0,
  needsActionCount = 0,
  currentCount = 0,
  finishedCount = 0,
  onRowNavigate,
  onNameClick,
  getActions,
  titleExtra,
  belowFiltersExtra,
  filterToggle,
  isLoading = false,
  isFetching = false,
  hasError = false,
  emptyLabel,
  isHeadingStacked = false,
  heading,
}) {
  const isFirstLoad = isLoading && rows.length === 0
  const isEmpty = !isFirstLoad && rows.length === 0
  const filterProps = { search, onSearchChange, year, onYearChange, years, selectValues, selectOptions, onSelectChange }

  return (
    <section className="min-w-0 w-full">
      <ListToolbar
        heading={heading ?? <TableHeading title={title} subtitle={subtitle} isStacked={isHeadingStacked} />}
        titleExtra={titleExtra}
        belowFiltersExtra={belowFiltersExtra}
        filters={filters}
        filterProps={filterProps}
        searchId={`${title ?? 'cards'}-filters`}
        filterToggle={filterToggle}
        filterRowClassName={titleExtra ? WITH_EXTRA_CLASS : undefined}
        extraClassName="ml-auto flex gap-2"
        scopeTabs={(
          <ScopeTabs
            filters={filters}
            scope={scope}
            onScopeChange={onScopeChange}
            allCount={allCount}
            needsActionCount={needsActionCount}
            currentCount={currentCount}
            finishedCount={finishedCount}
          />
        )}
      />

      {isFetching && !isFirstLoad ? (
        <p className="mt-2 text-xs text-gray-500">Updating...</p>
      ) : null}

      {isEmpty ? (
        <p className="px-2 py-6 text-center text-xs text-gray-500">
          {emptyMessage({ hasError, allCount, search, emptyLabel })}
        </p>
      ) : (
        <div className={`mt-4 grid gap-4 md:grid-cols-2 ${isFetching && !isFirstLoad ? 'opacity-60' : ''}`}>
          {isFirstLoad ? <LoadingCards /> : rows.map((row) => (
            <FacultyCard
              key={row.id}
              row={row}
              columns={columns}
              actions={getActions?.(row) ?? []}
              onNameClick={onNameClick ?? onRowNavigate}
              onNavigate={onRowNavigate}
            />
          ))}
        </div>
      )}
    </section>
  )
}

export default CardGrid
