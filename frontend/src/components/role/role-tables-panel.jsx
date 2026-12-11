import useRoleTableState from '../../hooks/table/use-role-table-state.js'
import useTableQuery from '../../hooks/table/use-table-query.js'
import useTabAudit from '../../hooks/table/use-tab-audit.js'
import CardOrTableView from '../table/card-or-table-view.jsx'
import DataTable from '../table/data-table.jsx'
import PacketDecisionTable from '../packets/packet-decision-table.jsx'
import FetGroupsOrTableView from '../fet-groups/fet-groups-or-table-view.jsx'
import RowDetail from '../row-detail/row-detail.jsx'
import SectionTabs from '../section-tabs.jsx'
import cardActionsFor from '../../lib/role/card-actions-for.js'
import { PACKET_STAGES } from '../../lib/role/packet-stages.js'
import { ROLE_TABLES, TABLES } from '../../lib/table/role-tables.js'

const EMPTY_TABLE_DATA = {
  rows: [],
  allCount: 0,
  needsActionCount: 0,
  currentCount: 0,
  finishedCount: 0,
  years: [],
}

function latestDetailRow(detailTabs, rows, id) {
  const opened = detailTabs.find((tab) => tab.id === id)
  const latest = (rows ?? []).find((row) => row.id === id)

  return latest ? { ...opened, ...latest } : opened
}

function filterInputPropsFor(state, data) {
  const { filters, patchFilters, selectKeys } = state

  return {
    onSearchChange: (search) => patchFilters({ search }),
    selectValues: {
      ...Object.fromEntries(selectKeys.map((key) => [key, filters[key] ?? ''])),
      from: filters.from ?? '',
      to: filters.to ?? '',
    },
    selectOptions: Object.fromEntries(selectKeys.map((key) => [key, data[key] ?? []])),
    onSelectChange: (key, value) => patchFilters({ [key]: value }),
  }
}

function yearPropsFor({ filters, patchFilters }, data) {
  return {
    year: filters.year || data.year || '',
    onYearChange: (year) => patchFilters({ year }),
    years: data.years ?? EMPTY_TABLE_DATA.years,
  }
}

function sharedPropsFor({ state, data, query, rows, navigateRow, titleExtra, hasFilterToggle }) {
  const { table, filters } = state

  return {
    columns: table.columns,
    rows,
    filters: table.filters,
    search: filters.search,
    sort: state.sort,
    onSort: state.onSort,
    allCount: data.allCount ?? 0,
    onRowNavigate: navigateRow,
    titleExtra,
    filterToggle: hasFilterToggle ? { isOpen: state.isFiltersOpen, onToggle: state.toggleFilters } : null,
    emptyLabel: table.emptyLabel,
    isHeadingStacked: Boolean(table.isHeadingStacked),
    isLoading: query.isPending,
    isFetching: query.isFetching,
    hasError: query.isError,
  }
}

function DetailView({ state, rows, isNameRecordLink }) {
  const { table, detailTabs, activeDetailId, closeDetailTab } = state

  return (
    <RowDetail
      key={activeDetailId}
      row={latestDetailRow(detailTabs, rows, activeDetailId)}
      onClose={() => closeDetailTab(activeDetailId)}
      hasFacultyRecord={isNameRecordLink || Boolean(table.hasFacultyRecord)}
      initialFacultyView={isNameRecordLink ? 'record' : 'dossier'}
      isForwarding={Boolean(table.needsForwarding)}
    />
  )
}

function RoleTablesPanel({
  roleName,
  facultyId,
  tableId,
  activeTableId,
  onTableChange,
  onRowNavigate,
  onNameClick,
  getRowHint,
  getExpandActions,
  titleExtra,
  heading,
  cardView,
  onCardViewChange,
  belowFiltersExtra,
  onDetailStateChange,
  initialFilters,
  initialGroup,
  hasFilterToggle = false,
  fetTeamLayout,
  onFetTeamLayoutChange,
  fetTeamActions,
  emptyAction,
  pageTabs,
  isNameRecordLink = false,
}) {
  const tableIds = tableId ? [tableId] : (ROLE_TABLES[roleName] ?? [])
  const state = useRoleTableState({ tables: TABLES, tableIds, initialFilters, activeTableId, onTableChange, onDetailStateChange })
  const { table, resolvedId, filters, detailTabs, activeDetailId } = state
  const query = useTableQuery(table, resolvedId, filters, facultyId, roleName)
  useTabAudit(resolvedId, table?.title)

  if (!table) {
    return null
  }

  const data = query.data ?? EMPTY_TABLE_DATA
  const packetStage = PACKET_STAGES[table.packets]
  const ListTable = table.decisions ? PacketDecisionTable : (table.hasCardView ? CardOrTableView : DataTable)
  const displayedRows = packetStage
    ? (data.rows ?? []).filter(packetStage.isShown)
    : (data.rows ?? EMPTY_TABLE_DATA.rows)
  const navigateRow = onRowNavigate ?? state.openDetailTab
  const cardActions = (row) => cardActionsFor(table, row, getExpandActions?.(row, resolvedId) ?? [], navigateRow)
  const tabs = tableIds.map((id) => ({ id, label: TABLES[id].title }))
  const filterInputProps = filterInputPropsFor(state, data)
  const yearProps = yearPropsFor(state, data)
  const hasLoaded = query.isSuccess && !query.isPlaceholderData
  const sharedProps = sharedPropsFor({ state, data, query, rows: displayedRows, navigateRow, titleExtra, hasFilterToggle })

  return (
    <div className="grid gap-4">
      {pageTabs ? (
        <SectionTabs
          tabs={pageTabs.tabs}
          activeId={pageTabs.activeId}
          onChange={(id) => (id === pageTabs.activeId ? state.showTable(resolvedId) : pageTabs.onChange(id))}
          trailing={pageTabs.trailing}
          detailTabs={detailTabs}
          activeDetailId={activeDetailId}
          onDetailChange={state.changeDetail}
          onDetailClose={state.closeDetailTab}
        />
      ) : tabs.length > 1 || detailTabs.length > 0 ? (
        <SectionTabs
          tabs={tabs}
          activeId={resolvedId}
          onChange={state.showTable}
          detailTabs={detailTabs}
          activeDetailId={activeDetailId}
          onDetailChange={state.changeDetail}
          onDetailClose={state.closeDetailTab}
        />
      ) : null}

      {activeDetailId ? (
        <DetailView state={state} rows={data.rows} isNameRecordLink={isNameRecordLink} />
      ) : table.layout === 'fet-groups' ? (
        <FetGroupsOrTableView
          {...sharedProps}
          {...fetTeamActions}
          onNameClick={isNameRecordLink ? state.openDetailTab : fetTeamActions?.onNameClick}
          hasTableView={Boolean(table.hasTableView)}
          view={fetTeamLayout}
          onViewChange={onFetTeamLayoutChange}
          title={table.titleFor?.[roleName] ?? table.title}
          groupBy={table.groupBy}
          filterProps={{ search: filters.search, ...filterInputProps, ...yearProps }}
          initialGroup={initialGroup}
          hasActiveFilters={state.hasActiveFilters}
          onClearFilters={state.clearFilters}
          getRowHint={getRowHint ? (row) => getRowHint(row, resolvedId) : undefined}
          emptyTitle={table.emptyTitle}
          emptyAction={emptyAction}
        />
      ) : table.layout === 'cards' ? (
        <CardOrTableView
          {...sharedProps}
          {...filterInputProps}
          tableId={resolvedId}
          hasLoaded={hasLoaded}
          title={table.title}
          subtitle={table.subtitle}
          heading={heading}
          view={cardView}
          onViewChange={onCardViewChange}
          getActions={cardActions}
          belowFiltersExtra={belowFiltersExtra}
          onNameClick={isNameRecordLink ? state.openDetailTab : undefined}
        />
      ) : (
        <ListTable
          {...sharedProps}
          {...filterInputProps}
          {...yearProps}
          tableId={resolvedId}
          hasLoaded={hasLoaded}
          decisions={table.decisions}
          title={table.title}
          subtitle={table.subtitle}
          rowMode={table.rowMode}
          scope={filters.scope}
          onScopeChange={(scope) => state.patchFilters({ scope })}
          allCount={packetStage ? displayedRows.length : data.allCount ?? 0}
          needsActionCount={packetStage ? displayedRows.filter(packetStage.needsAction).length : data.needsActionCount ?? 0}
          currentCount={data.currentCount ?? 0}
          finishedCount={data.finishedCount ?? 0}
          onNameClick={onNameClick}
          getRowHint={getRowHint ? (row) => getRowHint(row, resolvedId) : undefined}
          getExpandActions={getExpandActions ? (row) => getExpandActions(row, resolvedId) : undefined}
          getActions={table.hasCardView ? cardActions : undefined}
        />
      )}
    </div>
  )
}

export default RoleTablesPanel
