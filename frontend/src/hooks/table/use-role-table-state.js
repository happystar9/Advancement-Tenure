import { useState } from 'react'
import { cycleSort } from '../../lib/table/list-helpers.js'
import useDetailTabs from './use-detail-tabs.js'

const EMPTY_FILTERS = {
  search: '',
  scope: 'all',
  year: '',
  sort: '',
  dir: 'asc',
}

function selectKeysFrom(table) {
  return (table?.filters ?? [])
    .filter((filter) => filter.type === 'select')
    .map((filter) => filter.key)
}

function emptyFilters(table) {
  const scopeFilter = (table?.filters ?? []).find((filter) => filter.type === 'scope')
  const next = {
    ...EMPTY_FILTERS,
    scope: scopeFilter?.defaultScope ?? 'all',
    sort: table?.defaultSort?.key ?? '',
    dir: table?.defaultSort?.dir ?? 'asc',
  }

  for (const key of selectKeysFrom(table)) {
    next[key] = ''
  }

  if ((table?.filters ?? []).some((filter) => filter.type === 'dates')) {
    next.from = ''
    next.to = ''
  }

  return next
}

function hasActiveFilters(filters, table) {
  const empty = emptyFilters(table)

  return Object.keys(empty)
    .filter((key) => key !== 'sort' && key !== 'dir')
    .some((key) => (filters[key] ?? '') !== empty[key])
}

function nextSort(filters, key) {
  const next = cycleSort(filters.sort, filters.dir, key)

  return next ? { sort: next.key, dir: next.dir } : { sort: '', dir: 'asc' }
}

function isOffDefaultView(filter) {
  return filter.type === 'view' && filter.value !== filter.options[0]?.value
}

function hasSetFilter(initialFilters, table) {
  const hasSetValue = Object.entries(initialFilters ?? {}).some(([key, value]) => key !== 'search' && key !== 'scope' && Boolean(value))

  return hasSetValue || (table?.filters ?? []).some(isOffDefaultView)
}

function useRoleTableState({ tables, tableIds, initialFilters, activeTableId, onTableChange, onDetailStateChange }) {
  const [uncontrolledId, setUncontrolledId] = useState(tableIds[0])
  const [filters, setFilters] = useState(() => ({ ...emptyFilters(tables[tableIds[0]]), ...initialFilters }))
  const [isFiltersOpen, setIsFiltersOpen] = useState(() => hasSetFilter(initialFilters, tables[tableIds[0]]))
  const details = useDetailTabs(onDetailStateChange)
  const selectedId = activeTableId ?? uncontrolledId
  const resolvedId = tableIds.includes(selectedId) ? selectedId : tableIds[0]
  const table = tables[resolvedId]
  const selectKeys = selectKeysFrom(table)

  function selectTable(id) {
    if (activeTableId === undefined) {
      setUncontrolledId(id)
    }

    onTableChange?.(id)
    details.setActiveDetailId(null)
    setFilters(emptyFilters(tables[id]))
  }

  function showTable(id) {
    details.setActiveDetailId(null)
    onDetailStateChange?.(false)

    if (id !== resolvedId) {
      selectTable(id)
    }
  }

  function patchFilters(next) {
    setFilters((current) => ({ ...current, ...next }))
  }

  return {
    ...details,
    resolvedId,
    table,
    filters,
    patchFilters,
    showTable,
    selectKeys,
    isFiltersOpen,
    toggleFilters: () => setIsFiltersOpen((isOpen) => !isOpen),
    hasActiveFilters: hasActiveFilters(filters, table),
    clearFilters: () => setFilters(emptyFilters(table)),
    sort: filters.sort ? { key: filters.sort, dir: filters.dir } : null,
    onSort: (key) => patchFilters(nextSort(filters, key)),
  }
}

export default useRoleTableState
