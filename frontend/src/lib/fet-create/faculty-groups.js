// Sorting by "Division · Department" keeps each division and department together in a search list.
function divisionGroup(person) {
  return [person.division, person.department].filter(Boolean).join(' · ')
}

// Search lists show a division heading with department headings stacked under it.
function divisionHeading(person) {
  return person.division ?? ''
}

function departmentHeading(person) {
  return person.department ?? ''
}

function sortByDivision(people) {
  return [...people].sort((first, second) => divisionGroup(first).localeCompare(divisionGroup(second)))
}

export { departmentHeading, divisionGroup, divisionHeading, sortByDivision }
