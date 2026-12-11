const ADMIN_LINK_GROUPS = [
  {
    id: 'approve',
    label: 'Approve and Forward',
    links: [
      { view: 'dossiers', label: 'Dossiers Needing Approval' },
      { view: 'forwarding', label: 'Forward to Provost' },
      { view: 'mou', label: 'Upload Annual Evaluations and MOUs/LOAs' },
    ],
  },
  {
    id: 'monitor',
    label: 'Monitor FETs',
    links: [
      { view: 'needs-fet', label: 'Faculty Needing a FET' },
      { view: 'faculty', label: 'All Faculty' },
      { view: 'fet-progress', label: 'Review Progress' },
    ],
  },
  {
    id: 'records',
    label: 'Access and Records',
    links: [
      { view: 'access', label: 'Sharepoint Access' },
      { view: 'banner-conflicts', label: 'Banner Conflicts' },
      { view: 'audit-logs', label: 'Audit Logs' },
      { view: 'email-settings', label: 'Email Settings' },
    ],
  },
]

const MANAGE_ACCESS_LINK = { view: 'manage-access', label: 'Manage Access' }

function adminLinkItem({ view, label }) {
  return {
    id: `admin-${view}`,
    label,
    to: `/home?view=${view}`,
    roleName: 'admin',
    search: { view },
  }
}

function adminChildItems() {
  const items = ADMIN_LINK_GROUPS.map((group) => ({
    id: `admin-group-${group.id}`,
    label: group.label,
    isGroup: true,
    children: group.links.map(adminLinkItem),
  }))

  items.push(adminLinkItem(MANAGE_ACCESS_LINK))

  return items
}

export default adminChildItems
