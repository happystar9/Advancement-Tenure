import tableChoicesFor from '../../lib/table/table-choices.js'
import useCardTableView from '../../hooks/table/use-card-table-view.js'
import useRowChooser from '../../hooks/table/use-row-chooser.js'
import CardGrid from './card-grid.jsx'
import DataTable from './data-table.jsx'
import FetTeamChooser from '../fet-groups/fet-team-chooser.jsx'
import TableViewToggle from './table-view-toggle.jsx'

function primaryActionFor(getActions, row) {
  return getActions?.(row)?.[0] ?? null
}

// Rows that lead somewhere get clicked as a whole and do what the card's first button does.
function navigatingTableProps(getActions, onRowNavigate) {
  return {
    rowMode: 'navigate',
    onNameClick: onRowNavigate,
    onRowNavigate: function runPrimaryAction(row) {
      const action = primaryActionFor(getActions, row)

      if (action) {
        action.onClick(row)
        return
      }

      onRowNavigate(row)
    },
    getRowHint: function primaryActionHint(row) {
      const action = primaryActionFor(getActions, row)

      if (!action) {
        return `Open ${row.name}`
      }

      return action.hint ?? `${action.label} for ${row.name}`
    },
  }
}

// Rows with choices pop a small menu of them where the row was clicked.
function choosingTableProps(openRow) {
  return {
    rowMode: 'navigate',
    onRowNavigate: openRow,
    onNameClick: openRow,
    getRowHint: (row) => `Click for options for ${row.name}`,
  }
}

// onNameClick, when given, sends the name somewhere other than the row.
function tableRowProps(getActions, tableChoices, openRow, shared, onNameClick) {
  const rowProps = tableChoices
    ? choosingTableProps(openRow)
    : (shared.onRowNavigate ? navigatingTableProps(getActions, shared.onRowNavigate) : {})

  return onNameClick ? { ...rowProps, onNameClick } : rowProps
}

// Cards show each enabled choice as a button.
function cardActionsFor(getActions, getRowChoices) {
  if (!getRowChoices) {
    return getActions
  }

  return (row) => getRowChoices(row).filter((choice) => !choice.isDisabled)
}

// Pass view and onViewChange to keep the card/table choice outside; otherwise it is picked from the row count.
function CardOrTableView({
  tableId,
  hasLoaded,
  rows,
  getActions,
  getRowChoices,
  titleExtra,
  sort,
  onSort,
  view: chosenView,
  onViewChange,
  onNameClick,
  ...shared
}) {
  const [pickedView, setPickedView] = useCardTableView(tableId, rows.length, hasLoaded)
  const view = chosenView ?? pickedView
  const setView = onViewChange ?? setPickedView
  const tableChoices = tableChoicesFor(getActions, getRowChoices, shared.onRowNavigate)
  const { chooser, closeChooser, openRow } = useRowChooser(tableChoices, shared.onRowNavigate, { shouldAlwaysShowMenu: true })

  const headerExtra = (
    <>
      <TableViewToggle view={view} onChange={setView} />
      {titleExtra}
    </>
  )

  if (view === 'table') {
    const rowProps = tableRowProps(getActions, tableChoices, openRow, shared, onNameClick)

    return (
      <>
        <DataTable
          {...shared}
          {...rowProps}
          rows={rows}
          sort={sort}
          onSort={onSort}
          titleExtra={headerExtra}
        />
        {chooser ? <FetTeamChooser chooser={chooser} onClose={closeChooser} /> : null}
      </>
    )
  }

  return <CardGrid {...shared} onNameClick={onNameClick} rows={rows} getActions={cardActionsFor(getActions, getRowChoices)} titleExtra={headerExtra} />
}

export default CardOrTableView
