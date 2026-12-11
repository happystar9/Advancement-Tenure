import { useState } from 'react'
import useRowChooser from '../../hooks/table/use-row-chooser.js'
import DataTable from '../table/data-table.jsx'
import FetGroupList from './fet-group-list.jsx'
import FetTeamChooser from './fet-team-chooser.jsx'
import TableViewToggle from '../table/table-view-toggle.jsx'

function FetGroupsOrTableView({
  hasTableView = false,
  view: viewProp,
  onViewChange,
  columns,
  sort,
  onSort,
  titleExtra,
  onNameClick,
  getRowChoices,
  ...listProps
}) {
  const [ownView, setOwnView] = useState('list')
  const view = viewProp ?? ownView
  const setView = onViewChange ?? setOwnView
  const { chooser, closeChooser, openRow } = useRowChooser(getRowChoices, listProps.onRowNavigate)
  const chooserMenu = chooser ? <FetTeamChooser chooser={chooser} onClose={closeChooser} /> : null
  const rowProps = { onRowNavigate: openRow, onNameClick }

  if (!hasTableView) {
    return (
      <>
        <FetGroupList {...listProps} {...rowProps} titleExtra={titleExtra} />
        {chooserMenu}
      </>
    )
  }

  const headerExtra = (
    <>
      <TableViewToggle view={view} onChange={setView} otherLabel="List View" />
      {titleExtra}
    </>
  )

  if (view !== 'table') {
    return (
      <>
        <FetGroupList {...listProps} {...rowProps} titleExtra={headerExtra} />
        {chooserMenu}
      </>
    )
  }

  return (
    <>
      <DataTable
        {...listProps.filterProps}
        rowMode="navigate"
        title={listProps.title}
        columns={columns}
        rows={listProps.rows}
        filters={listProps.filters}
        sort={sort}
        onSort={onSort}
        allCount={listProps.allCount}
        onRowNavigate={openRow}
        onNameClick={onNameClick}
        getRowHint={listProps.getRowHint}
        filterToggle={listProps.filterToggle}
        hasActiveFilters={listProps.hasActiveFilters}
        onClearFilters={listProps.onClearFilters}
        titleExtra={headerExtra}
        emptyTitle={listProps.emptyTitle}
        emptyLabel={listProps.emptyLabel}
        emptyAction={listProps.emptyAction}
        isLoading={listProps.isLoading}
        isFetching={listProps.isFetching}
        hasError={listProps.hasError}
      />
      {chooserMenu}
    </>
  )
}

export default FetGroupsOrTableView
