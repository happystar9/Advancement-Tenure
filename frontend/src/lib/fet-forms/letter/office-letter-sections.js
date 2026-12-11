const RESPONSE_ROLES = ['candidate', 'chair', 'dean']

const ROLE_NAMES = {
  candidate: 'Candidate',
  chair: 'Department Chair',
  dean: 'Division Dean',
}

const WAITING_ON = {
  candidate: 'the candidate',
  chair: 'the Chair',
  dean: 'the Dean',
}

function findLetterResponse(responses, authorRole) {
  return (
    (responses ?? []).find(
      (item) => item.authorRole === authorRole,
    ) ?? null
  )
}

function ownAuthorRole(roleName) {
  if (roleName === 'division_dean') {
    return 'dean'
  }

  if (roleName === 'department_chair') {
    return 'chair'
  }

  if (roleName === 'faculty_member') {
    return 'candidate'
  }

  return null
}

function responseRoleName(authorRole) {
  return ROLE_NAMES[authorRole] || ''
}

function responseHeading(authorRole, personName = '') {
  const label = `${responseRoleName(authorRole)} Response`

  return personName ? `${personName}\n(${label})` : label
}

function waitingOnLabel(authorRole) {
  return `Waiting on ${WAITING_ON[authorRole] || 'this response'}.`
}

function otherResponseRoles(ownRole) {
  return RESPONSE_ROLES.filter((role) => role !== ownRole)
}

export {
  RESPONSE_ROLES,
  findLetterResponse,
  otherResponseRoles,
  ownAuthorRole,
  responseHeading,
  responseRoleName,
  waitingOnLabel,
}
