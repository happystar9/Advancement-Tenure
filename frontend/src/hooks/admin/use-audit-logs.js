import { useInfiniteQuery } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { fetchAuditLogs } from '../../api/audit-logs.js'

const EMPTY_FILTERS = {
  tab: 'activity',
  from: '',
  to: '',
  search: '',
  action: '',
  area: '',
  tableName: '',
  rowId: '',
  targetLabel: '',
  unusual: false,
  reason: '',
}

const LABEL_KEYS = ['targetLabel']
const SEARCH_DELAY_MS = 300

function queryFilters(filters) {
  return Object.fromEntries(Object.entries(filters).filter(([key]) => !LABEL_KEYS.includes(key)))
}

function useAuditLogs(initialFilters = {}) {
  const [filters, setFilters] = useState({ ...EMPTY_FILTERS, ...initialFilters })
  const [searchText, setSearchText] = useState('')
  const logs = useInfiniteQuery({
    queryKey: ['audit-logs', queryFilters(filters)],
    queryFn: ({ pageParam }) => fetchAuditLogs(queryFilters(filters), pageParam),
    initialPageParam: 0,
    getNextPageParam: (lastPage) => lastPage?.nextOffset ?? undefined,
  })

  useEffect(() => {
    const timer = window.setTimeout(() => {
      setFilters((current) => ({ ...current, search: searchText.trim() }))
    }, SEARCH_DELAY_MS)

    return () => window.clearTimeout(timer)
  }, [searchText])

  function setFilter(key, value) {
    setFilters((current) => ({ ...current, [key]: value }))
  }

  function setTab(tab) {
    setFilters((current) => ({ ...current, tab, action: '', area: '' }))
  }

  function filterRecord(entry) {
    setFilters((current) => ({
      ...current,
      tableName: entry.target.tableName,
      rowId: entry.target.rowId,
      targetLabel: entry.targetLabel,
    }))
  }

  function clearRecord() {
    setFilters((current) => ({ ...current, tableName: '', rowId: '', targetLabel: '' }))
  }

  function resetFilters() {
    setFilters((current) => ({ ...EMPTY_FILTERS, tab: current.tab }))
    setSearchText('')
  }

  return {
    filters,
    searchText,
    setSearchText,
    entries: logs.data?.pages.flatMap((page) => page?.items ?? []) ?? [],
    isLoading: logs.isLoading,
    error: logs.error,
    hasMore: Boolean(logs.hasNextPage),
    isLoadingMore: logs.isFetchingNextPage,
    loadMore: logs.fetchNextPage,
    setFilter,
    setTab,
    filterRecord,
    clearRecord,
    resetFilters,
  }
}

export default useAuditLogs
