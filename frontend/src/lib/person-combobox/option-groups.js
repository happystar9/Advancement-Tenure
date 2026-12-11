const SEARCH_FIELDS = ['name', 'department', 'division', 'rank', 'reviewType', 'reviewTypeLabel', 'roleLabel']

function matchesPerson(person, query) {
  const text = String(query ?? '').trim().toLowerCase()

  if (!text) {
    return true
  }

  return SEARCH_FIELDS.some((field) => String(person[field] ?? '').toLowerCase().includes(text))
}

function addToSection(group, label, person) {
  const last = group.sections.at(-1)

  if (last && last.label === label) {
    last.people.push(person)
    return
  }

  group.sections.push({ key: `${group.key}-${group.sections.length}-${label}`, label, people: [person] })
}

// Runs of people with the same heading become one group; with subgroupFor, runs inside a group become sections.
// People with no subgroup sit at the top of their group; people with no group get no subgroup either.
function groupOptions(people, groupFor = null, subgroupFor = null) {
  const groups = []

  for (const person of people) {
    const label = groupFor ? groupFor(person) : ''
    const sublabel = label && subgroupFor ? subgroupFor(person) : ''
    const last = groups.at(-1)
    const group = last && last.label === label
      ? last
      : { key: `${groups.length}-${label}`, label, people: [], sections: [] }

    if (group !== last) {
      groups.push(group)
    }

    if (sublabel) {
      addToSection(group, sublabel, person)
    } else {
      group.people.push(person)
    }
  }

  return groups
}

export { groupOptions, matchesPerson }
