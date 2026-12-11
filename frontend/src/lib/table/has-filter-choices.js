// Mirrors what ToolbarFilter renders: dropdowns with no choices render nothing.
function hasFilterChoices(filter, { years = [], selectOptions = {} } = {}) {
  if (filter.type === 'year') {
    return years.length > 0
  }

  if (filter.type === 'select') {
    return (filter.options ?? selectOptions[filter.key] ?? []).length > 0
  }

  return true
}

export default hasFilterChoices
