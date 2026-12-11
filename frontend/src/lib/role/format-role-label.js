const FULL_ROLE_LABELS = { atc: 'Advancement & Tenure Committee' }

export function formatRoleLabel(name) {
  if (FULL_ROLE_LABELS[name]) {
    return FULL_ROLE_LABELS[name]
  }

  return name
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}
