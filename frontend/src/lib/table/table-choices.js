// Rows that only offer actions open them in the same click menu as rows with choices.
function tableChoicesFor(getActions, getRowChoices, onRowNavigate) {
  if (getRowChoices) {
    return getRowChoices
  }

  if (onRowNavigate || !getActions) {
    return null
  }

  return (row) => (getActions(row) ?? []).filter(Boolean)
}

export default tableChoicesFor
