const STATUS_LABELS = {
  not_started: 'Not shared yet',
  pending: 'Sharing',
  active: 'Shared in SharePoint',
  failed: 'Share failed',
  revoking: 'Revocation pending',
  revoked: 'SharePoint access ended',
}

const ROLE_LABELS = {
  fet_lead: 'Lead',
  fet_member: 'Member',
}

function statusLabel(review) {
  if (review.isAwaitingAa) {
    return 'Waiting on Academic Affairs'
  }

  return STATUS_LABELS[review.sharePointStatus] || review.sharePointStatus
}

function memberEndLabel(member) {
  if (!member.accessEndsAt) {
    return 'Not granted yet'
  }

  const when = new Date(member.accessEndsAt).toLocaleString()

  return member.isOpen ? `Open until ${when}` : `Ended ${when}`
}

function canGrant(review) {
  if (review.sharePointStatus !== 'active') {
    return true
  }

  return review.members.some((member) => !member.isOpen)
}

function hasOpenMember(review) {
  return review.members.some((member) => member.isOpen)
}

export { ROLE_LABELS, canGrant, hasOpenMember, memberEndLabel, statusLabel }
