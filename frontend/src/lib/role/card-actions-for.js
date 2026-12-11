// Card buttons come from the page first, then from the table's own card action, which opens the row.
function cardActionsFor(table, row, pageActions, onNavigate) {
  if (pageActions.length > 0) {
    return pageActions
  }

  const action = table.cardAction?.(row) ?? (table.cardActionLabel ? { label: table.cardActionLabel } : null)

  return action ? [{ ...action, onClick: () => onNavigate(row) }] : []
}

export default cardActionsFor
