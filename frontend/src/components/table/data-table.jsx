import { useMemo } from 'react'

import { useTable } from '@tanstack/react-table'

import LoadingRows from './table-loading.jsx'

import {
  EMPTY_ROWS,
  TABLE_FEATURES,
  emptyMessage,
  toColumnDefs,
} from './table-setup.js'

import TableHeader from './table-header.jsx'

import TableRow from './table-row.jsx'

import TableToolbar from './table-toolbar.jsx'

import ListToolbar from './list-toolbar.jsx'

import ScopeTabs from './filters/scope-tabs.jsx'

import FetTeamsEmpty from '../fet-groups/fet-teams-empty.jsx'
import TableHeading from './table-heading.jsx'

function DataTable({
  title,
  subtitle,
  columns,
  rows,
  rowMode = 'none',
  filters = [],
  search,
  onSearchChange,
  scope,
  onScopeChange,
  year,
  onYearChange,
  years = [],
  selectValues = {},
  selectOptions = {},
  onSelectChange,
  sort,
  onSort,
  allCount = 0,
  needsActionCount = 0,
  currentCount = 0,
  finishedCount = 0,
  onRowNavigate,
  onNameClick,
  getRowHint,
  getExpandActions,
  filterToggle,
  hasActiveFilters = false,
  onClearFilters,
  titleExtra,
  belowFiltersExtra,
  isLoading = false,
  isFetching = false,
  hasError = false,
  emptyLabel,
  emptyTitle,
  emptyAction,
  isHeadingStacked = false,
  heading,
}) {
  const columnDefs = useMemo(
    () => toColumnDefs(columns),
    [columns],
  )

  const table = useTable({
    features: TABLE_FEATURES,
    columns: columnDefs,
    data: rows.length > 0 ? rows : EMPTY_ROWS,
    getRowId: function getRowId(row) {
      return String(row.id)
    },
    getRowCanExpand: function getRowCanExpand() {
      return rowMode === 'expand'
    },
  })

  const isFirstLoad = isLoading && rows.length === 0
  const isEmpty = !isFirstLoad && rows.length === 0

  return (
    <section className="min-w-0 w-full rounded-2xl bg-white p-4 shadow-sm ring-1 ring-badger-100">
      {filterToggle && filters.length > 0 ? (
        <ListToolbar
          heading={heading ?? <TableHeading title={title} subtitle={subtitle} isStacked={isHeadingStacked} />}
          filters={filters}
          filterProps={{ search, onSearchChange, year, onYearChange, years, selectValues, selectOptions, onSelectChange }}
          searchId={`${title ?? 'table'}-filters`}
          filterToggle={filterToggle}
          titleExtra={titleExtra}
          belowFiltersExtra={belowFiltersExtra}
          hasActiveFilters={hasActiveFilters}
          onClearFilters={onClearFilters}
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
      ) : filters.length > 0 ? (
        <TableToolbar
          title={title}
          filters={filters}
          search={search}
          onSearchChange={onSearchChange}
          scope={scope}
          onScopeChange={onScopeChange}
          year={year}
          onYearChange={onYearChange}
          years={years}
          allCount={allCount}
          needsActionCount={needsActionCount}
          currentCount={currentCount}
          finishedCount={finishedCount}
          selectValues={selectValues}
          selectOptions={selectOptions}
          onSelectChange={onSelectChange}
          searchId={`${title ?? 'table'}-filters`}
          titleExtra={titleExtra}
        />
      ) : titleExtra ? (
        <div className="flex flex-wrap items-center justify-between gap-3">
          {title ? <h3 className="text-sm font-semibold text-badger-800">{title}</h3> : <span />}
          {titleExtra}
        </div>
      ) : title ? (
        <h3 className="text-sm font-semibold text-badger-800">
          {title}
        </h3>
      ) : null}

      {isFetching && !isFirstLoad ? (
        <p className="mt-2 text-xs text-gray-500">
          Updating...
        </p>
      ) : null}

      {isEmpty && emptyTitle ? (
        <FetTeamsEmpty
          hasError={hasError}
          hasActiveFilters={hasActiveFilters}
          onClearFilters={onClearFilters}
          title={emptyTitle}
          message={emptyLabel}
          action={emptyAction}
        />
      ) : isEmpty ? (
        <p className="px-2 py-6 text-center text-xs text-gray-500">
          {emptyMessage({
            hasError,
            allCount,
            search,
            emptyLabel,
          })}
        </p>
      ) : (
        <div
          className={`-mx-4 mt-3 w-[calc(100%+2rem)] min-w-0 ${
            isFetching && !isFirstLoad ? 'opacity-60' : ''
          }`}
        >
          <table className="w-full table-fixed border-collapse text-left text-sm">
            <TableHeader table={table} sort={sort} onSort={onSort} />

            {isFirstLoad ? (
              <LoadingRows columnCount={columnDefs.length || 1} />
            ) : (
              <tbody>
                {table.getRowModel().rows.map((row) => (
                  <TableRow
                    key={row.id}
                    row={row}
                    rowMode={rowMode}
                    onNavigate={onRowNavigate}
                    onNameClick={onNameClick}
                    getRowHint={getRowHint}
                    getExpandActions={getExpandActions}
                  />
                ))}
              </tbody>
            )}
          </table>
        </div>
      )}
    </section>
  )
}

export default DataTable
