import roleText from '../sidebar/role-text.js'
import { isRecentFetForward } from '../fet-forms/shared/form-review-helpers.js'
import { FET_ROLES } from '../login/role-path.js'

const ADMINISTRATION = 'Administration'
const NO_DIVISION = 'Other faculty'
// Plain faculty need no role line.
const PLAIN_ROLES = new Set(['faculty_member'])

function personName(person) {
  return `${person.firstName ?? ''} ${person.lastName ?? ''}`.trim()
}

// Counts the teams the person's sidebar lists: cleared by Academic Affairs and not long since sent on.
function isListedTeam(team) {
  return team.isAaCleared !== false && isRecentFetForward(team)
}

function fetCounts(teams) {
  const counts = new Map()

  for (const team of (teams ?? []).filter(isListedTeam)) {
    for (const member of team.roster ?? []) {
      const id = String(member.id)

      counts.set(id, (counts.get(id) ?? 0) + 1)
    }
  }

  return counts
}

function personRoleNames(person) {
  return person.roleNames?.length ? person.roleNames : [person.roleName].filter(Boolean)
}

// Every role worth naming, so someone who is faculty and on A&T shows both on one line.
function rolesLabel(roleNames) {
  const labels = roleNames
    .filter((name) => !PLAIN_ROLES.has(name) && !FET_ROLES.has(name))
    .map((name) => roleText(name))

  return [...new Set(labels)].join(', ')
}

function toEntry(person, counts) {
  const isStaff = person.kind === 'staff'
  const roleName = FET_ROLES.has(person.roleName) ? 'faculty_member' : person.roleName
  const roleNames = personRoleNames(person)
  const name = personName(person)
  const roleLabel = rolesLabel(roleNames)
  const facultyId = person.facultyId ?? (isStaff ? null : person.id)

  return {
    key: `${person.kind}-${person.id}`,
    label: name,
    roleName,
    roleNames,
    roleLabel,
    group: isStaff ? ADMINISTRATION : (person.division || NO_DIVISION),
    department: isStaff ? '' : (person.department || ''),
    facultyId,
    staffId: person.staffId ?? (isStaff ? person.id : null),
    fetCount: facultyId ? (counts.get(String(facultyId)) ?? 0) : null,
    searchText: [name, roleLabel].filter(Boolean).join(' ').toLowerCase(),
  }
}

function byLabel(left, right) {
  return left.label.localeCompare(right.label)
}

function masqueradePeople(people, teams) {
  const counts = fetCounts(teams)

  return (people ?? [])
    .filter((person) => personName(person))
    .map((person) => toEntry(person, counts))
    .sort(byLabel)
}

function matchRank(entry, query) {
  const name = entry.label.toLowerCase()

  if (name.startsWith(query)) {
    return 0
  }

  if (name.split(/\s+/).some((word) => word.startsWith(query))) {
    return 1
  }

  return 2
}

// Best matches first: names that start with the search, then any word that does, then the rest.
function searchPeople(entries, query) {
  const text = String(query ?? '').trim().toLowerCase()

  if (!text) {
    return entries
  }

  return entries
    .filter((entry) => entry.searchText.includes(text))
    .map((entry) => ({ entry, rank: matchRank(entry, text) }))
    .sort((left, right) => left.rank - right.rank || byLabel(left.entry, right.entry))
    .map((item) => item.entry)
}

function groupOrder(label) {
  if (label === ADMINISTRATION) {
    return 2
  }

  return label === NO_DIVISION ? 1 : 0
}

function rolesFirst(roleName) {
  return function compare(left, right) {
    const leftRank = left.roleName === roleName ? 0 : 1
    const rightRank = right.roleName === roleName ? 0 : 1

    return leftRank - rightRank || byLabel(left, right)
  }
}

function departmentSections(division, people) {
  const departments = new Map()

  for (const entry of people) {
    if (!departments.has(entry.department)) {
      departments.set(entry.department, [])
    }

    departments.get(entry.department).push(entry)
  }

  return [...departments.entries()]
    .map(([label, members]) => ({
      key: `department-${division}-${label}`,
      label,
      people: members.sort(rolesFirst('department_chair')),
    }))
    .sort((left, right) => left.label.localeCompare(right.label))
}

// Deans and anyone without a department sit at the top of their division; everyone else is in a department.
function divisionGroup(label, people) {
  if (label === ADMINISTRATION) {
    return { key: `division-${label}`, label, people, sections: [] }
  }

  const isInDivision = (entry) => entry.roleName === 'division_dean' || !entry.department
  const direct = people.filter(isInDivision).sort(rolesFirst('division_dean'))

  return {
    key: `division-${label}`,
    label,
    people: direct,
    sections: departmentSections(label, people.filter((entry) => !isInDivision(entry))),
  }
}

// Divisions A to Z, then faculty without one, then Administration.
function groupPeople(entries) {
  const groups = new Map()

  for (const entry of entries) {
    if (!groups.has(entry.group)) {
      groups.set(entry.group, [])
    }

    groups.get(entry.group).push(entry)
  }

  return [...groups.entries()]
    .map(([label, people]) => divisionGroup(label, people))
    .sort((left, right) => groupOrder(left.label) - groupOrder(right.label) || left.label.localeCompare(right.label))
}

// Divisions start open and departments start closed; a toggle flips a section from its default.
function isSectionOpen(key, toggledKeys) {
  const isOpenByDefault = key.startsWith('division-')

  return toggledKeys.has(key) ? !isOpenByDefault : isOpenByDefault
}

function groupSize(group) {
  return group.people.length + group.sections.reduce((total, section) => total + section.people.length, 0)
}

// The people the arrow keys can reach: those in open sections, in the order they are shown.
function visiblePeople(groups, toggledKeys) {
  return groups.flatMap((group) => {
    if (!isSectionOpen(group.key, toggledKeys)) {
      return []
    }

    return [
      ...group.people,
      ...group.sections.flatMap((section) => (isSectionOpen(section.key, toggledKeys) ? section.people : [])),
    ]
  })
}

function fetBadge(count) {
  if (count === null || count === undefined) {
    return null
  }

  if (count === 0) {
    return { label: 'Not on a FET', isOnFet: false }
  }

  return { label: count === 1 ? 'On 1 FET' : `On ${count} FETs`, isOnFet: true }
}

function optionIdFor(listId, entry) {
  return `${listId}-${entry.key}`
}

export {
  fetBadge,
  groupPeople,
  groupSize,
  isSectionOpen,
  masqueradePeople,
  optionIdFor,
  searchPeople,
  visiblePeople,
}
