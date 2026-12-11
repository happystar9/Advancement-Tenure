import { hasActionPlanFiles } from '../dossier/dossier-walk-groups.js'
import adminChildItems from './sidebar-admin-items.js'
import { NAV_ITEMS, ROLE_LABELS, ROLE_TABS } from './sidebar-config.js'
import { reviewRoleForTeam } from '../fet-forms/shared/can-edit-review-forms.js'
import { HIDDEN_PARAMS, isFetRole } from '../login/role-path.js'

const ITEM_CLASS =
  'flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition'

const HIDDEN_QUERY_KEYS = [...HIDDEN_PARAMS, 'prepare']

function screenHref(pathname, extra = {}) {
  const params = new URLSearchParams()

  for (const [key, value] of Object.entries(extra)) {
    if (value && !HIDDEN_QUERY_KEYS.includes(key)) {
      params.set(key, String(value))
    }
  }

  const query = params.toString()

  return query ? `${pathname}?${query}` : pathname
}

function tabClassName({ isActive }) {
  const color = isActive
    ? 'bg-white/10 text-orange-400'
    : 'text-white hover:bg-white/5 hover:text-orange-400'

  return `${ITEM_CLASS} ${color}`
}

function fetTabItems(teams, viewer, fetSidebarLabel) {
  return teams.flatMap((team) => {
    const roleName = reviewRoleForTeam('fet_lead', team, viewer.facultyId)

    if (!roleName || team.isAaCleared === false) {
      return []
    }

    return [{
      id: `fet-${team.reviewId}`,
      label: fetSidebarLabel(team, viewer.facultyId),
      to: '/home',
      roleName,
      reviewId: String(team.reviewId),
    }]
  })
}

function isItemActive(item, isActive, isOnFetPage, selectedReviewId, searchParams) {
  if (item.reviewId) {
    return isOnFetPage && String(item.reviewId) === String(selectedReviewId) && !searchParams.get('view')
  }

  if (item.search?.view) {
    return searchParams.get('view') === item.search.view
  }

  return isActive && !isOnFetPage && !searchParams.get('view')
}

function dossierLink(tabId) {
  const item = NAV_ITEMS[tabId]

  return {
    to: screenHref('/home', item.search ?? {}),
    roleName: item.roleName,
  }
}

function actionPlanItem() {
  return {
    id: 'actionPlan',
    label: NAV_ITEMS.actionPlan.label,
    ...dossierLink('actionPlan'),
    search: NAV_ITEMS.actionPlan.search,
  }
}

function dossierChildItems(categories) {
  return hasActionPlanFiles(categories) ? [actionPlanItem()] : []
}

function rootTabs(tabs) {
  const children = tabs.filter((item) => item.parentId)

  return tabs
    .filter((item) => !item.parentId)
    .map((item) => ({
      ...item,
      children: children.filter((child) => child.parentId === item.id),
    }))
}

function menuTabs(tabs, { isDossierPage = false, categories } = {}) {
  return rootTabs(tabs).map((item) => {
    if (item.id === 'admin') {
      return { ...item, children: adminChildItems() }
    }

    if (item.id !== 'dossier' || !isDossierPage) {
      return item
    }

    return {
      ...item,
      children: dossierChildItems(categories),
    }
  })
}

const OFFICE_TABS = {
  department_chair: 'departmentChair',
  division_dean: 'divisionDean',
}

function tabsForRole(activeRole, officeName) {
  const tabs = [...(ROLE_TABS[activeRole] ?? [])]
  const officeTab = OFFICE_TABS[officeName]

  if (officeTab && !tabs.includes(officeTab)) {
    tabs.push(officeTab)
  }

  return tabs
}

const TAB_ORDER = [
  'dossier',
  'departmentChair',
  'divisionDean',
  'fetTeams',
  'atc',
  'admin',
  'president',
  'provost',
  'board',
]

function tabsForRoles(roleNames, officeName) {
  const wanted = new Set()

  for (const roleName of roleNames) {
    for (const tabId of tabsForRole(roleName, officeName)) {
      wanted.add(tabId)
    }
  }

  return TAB_ORDER.filter((tabId) => wanted.has(tabId))
}

function sidebarTabs({ roleNames, activeRole, teams, viewer, labelForTeam, officeName }) {
  const roles = roleNames?.length ? roleNames : [activeRole].filter(Boolean)

  return tabsForRoles(roles, officeName).flatMap((tabId) => {
    if (tabId === 'fetTeams') {
      return fetTabItems(teams, viewer, labelForTeam)
    }

    const item = NAV_ITEMS[tabId]

    if (!item) {
      return []
    }

    const to = tabId === 'dossier' && viewer.facultyId
      ? '/facultylandingpage'
      : screenHref('/home', item.search ?? {})

    return [
      {
        id: tabId,
        ...item,
        to,
        roleName: item.roleName,
      },
    ]
  })
}

const RANKED_ROLES = [
  'president',
  'provost',
  'admin',
  'board_of_trustees',
  'atc',
  'division_dean',
  'department_chair',
  'faculty_member',
  'fet_lead',
  'fet_member',
]

function highestRole(roleNames) {
  const names = roleNames.filter(Boolean)

  return RANKED_ROLES.find((roleName) => names.includes(roleName)) || names[0] || ''
}

function labelWithRole(label, roleName) {
  const name = String(label || '').replace(/\s+\([^)]*\)$/, '')
  const role = ROLE_LABELS[roleName]

  return role ? `${name} (${role})` : name
}

export {
  ITEM_CLASS,
  fetTabItems,
  highestRole,
  isFetRole,
  isItemActive,
  labelWithRole,
  menuTabs,
  screenHref,
  sidebarTabs,
  tabClassName,
  tabsForRole,
}
