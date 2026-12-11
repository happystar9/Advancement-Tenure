import { useEffect, useRef } from 'react'
import useActiveGroup from '../../hooks/fet-groups/use-active-group.js'
import FetGroupRail, { FetGroupChips } from './fet-group-rail.jsx'
import { groupAnchorId, groupFetRows, scrollToGroup } from '../../lib/table/fet-groups.js'
import FetTeamRow from './fet-team-row.jsx'
import FetTeamsEmpty from './fet-teams-empty.jsx'
import ListToolbar from '../table/list-toolbar.jsx'

const LOADING_ROWS = [0, 1, 2]

function headerSummary(rows) {
  const behindCount = rows.filter((row) => row.isBehind).length
  const teams = rows.length === 1 ? '1 team' : `${rows.length} teams`

  return { behindCount, teams }
}

function ListHeading({ title, rows, hint }) {
  const { behindCount, teams } = headerSummary(rows)

  return (
    <div>
      <h2 className="text-2xl font-bold text-badger-800">{title}</h2>
      {hint ? <p className="mt-1 text-sm text-gray-600">{hint}</p> : null}
      {rows.length > 0 ? (
        <p className="mt-1 text-xs text-gray-500">
          {behindCount > 0 ? <span className="font-semibold text-red-700">{behindCount} behind schedule · </span> : null}
          {teams}
        </p>
      ) : null}
    </div>
  )
}

function GroupHeading({ group }) {
  const behindCount = group.rows.filter((row) => row.isBehind).length
  const count = group.rows.length === 1 ? '1 faculty' : `${group.rows.length} faculty`

  return (
    <div>
      <p className="text-[11px] font-semibold uppercase tracking-wide text-gray-500">{group.tag}</p>
      <div className="mt-1 flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <h3 className="text-base font-bold leading-snug text-badger-800">{group.label}</h3>
        <p className="text-xs text-gray-500">
          {count}
          {behindCount > 0 ? <span className="font-semibold text-red-700"> · {behindCount} behind</span> : null}
        </p>
      </div>
    </div>
  )
}

function GroupSection({ group, getRowHint, onRowNavigate, onNameClick }) {
  return (
    <section id={groupAnchorId(group.id)} className="flex min-w-0 scroll-mt-24 flex-col gap-3 lg:scroll-mt-6">
      <GroupHeading group={group} />

      {group.rows.length === 0 ? (
        <p className="flex-1 rounded-2xl border border-dashed border-badger-200 px-4 py-5 text-xs text-gray-500">
          No faculty at this step.
        </p>
      ) : (
        <ul className="min-w-0 flex-1 divide-y divide-badger-100 overflow-visible rounded-2xl border border-badger-100 bg-white shadow-sm">
          {group.rows.map((row) => (
            <FetTeamRow key={row.id} row={row} hint={getRowHint?.(row)} onOpen={onRowNavigate} onNameClick={onNameClick} />
          ))}
        </ul>
      )}
    </section>
  )
}

function useScrollToGroup(groupId, isReady) {
  const hasScrolled = useRef(false)

  useEffect(() => {
    if (!groupId || !isReady || hasScrolled.current) {
      return
    }

    hasScrolled.current = true
    scrollToGroup(groupId)
  }, [groupId, isReady])
}

function FetGroupList({
  title,
  rows,
  groupBy,
  filters = [],
  filterProps,
  initialGroup,
  onRowNavigate,
  onNameClick,
  getRowHint,
  listHint,
  titleExtra,
  hasActiveFilters = false,
  onClearFilters,
  filterToggle,
  emptyTitle,
  emptyLabel,
  emptyAction,
  isLoading = false,
  isFetching = false,
  hasError = false,
}) {
  const isFirstLoad = isLoading && rows.length === 0
  const groups = groupFetRows(rows, groupBy)
  const isEmpty = !isFirstLoad && (hasError || rows.length === 0)
  const hasGroups = !isFirstLoad && !isEmpty
  const { activeId, jumpToGroup } = useActiveGroup(groups.map((group) => group.id), hasGroups)
  useScrollToGroup(initialGroup, !isFirstLoad && rows.length > 0)

  return (
    <section className="min-w-0 w-full">
      <ListToolbar
        heading={<ListHeading title={title} rows={rows} hint={listHint} />}
        searchId={`${title}-filters`}
        isBottomAligned
        filters={filters}
        filterProps={filterProps}
        titleExtra={titleExtra}
        hasActiveFilters={hasActiveFilters}
        onClearFilters={onClearFilters}
        filterToggle={filterToggle}
      />
      {hasGroups ? <FetGroupChips groups={groups} activeId={activeId} onJump={jumpToGroup} /> : null}

      {isFetching && !isFirstLoad ? <p className="mt-2 text-xs text-gray-500">Updating...</p> : null}

      {isFirstLoad ? (
        <div className="mt-6 grid gap-3">
          {LOADING_ROWS.map((index) => (
            <div key={index} className="h-24 animate-pulse rounded-2xl border border-badger-100 bg-badger-50/60" />
          ))}
        </div>
      ) : null}

      {isEmpty ? (
        <FetTeamsEmpty
          hasError={hasError}
          hasActiveFilters={hasActiveFilters}
          onClearFilters={onClearFilters}
          title={emptyTitle}
          message={emptyLabel}
          action={emptyAction}
        />
      ) : null}

      {hasGroups ? (
        <div className="mt-6 lg:grid lg:grid-cols-[16rem_minmax(0,1fr)] lg:gap-8">
          <FetGroupRail title={groupBy === 'year' ? 'Years' : 'Stages'} groups={groups} activeId={activeId} onJump={jumpToGroup} />
          <div className={`grid min-w-0 gap-8 ${isFetching ? 'opacity-60' : ''}`}>
            {groups.map((group) => (
              <GroupSection
                key={group.id}
                group={group}
                getRowHint={getRowHint}
                onRowNavigate={onRowNavigate}
                onNameClick={onNameClick}
              />
            ))}
          </div>
        </div>
      ) : null}
    </section>
  )
}

export default FetGroupList
