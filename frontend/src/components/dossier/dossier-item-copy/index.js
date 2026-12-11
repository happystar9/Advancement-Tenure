import ADMIN_COPY from './admin.js'
import CHAIR_COPY from './chair.js'
import DEAN_COPY from './dean.js'
import FACULTY_COPY from './faculty.js'
import REVIEWER_COPY from './reviewer.js'

const COPY_BY_AUDIENCE = {
  admin: ADMIN_COPY,
  chair: CHAIR_COPY,
  dean: DEAN_COPY,
  reviewer: REVIEWER_COPY,
}

const AUDIENCE_BY_ROLE = {
  admin: 'admin',
  department_chair: 'chair',
  division_dean: 'dean',
}

function audienceForRole(roleName) {
  return AUDIENCE_BY_ROLE[roleName] || 'reviewer'
}

function descriptionForLabel(label, audience = 'faculty') {
  const audienceCopy = COPY_BY_AUDIENCE[audience]

  if (!audienceCopy) {
    return FACULTY_COPY[label] || ''
  }

  return audienceCopy[label] || REVIEWER_COPY[label] || FACULTY_COPY[label] || ''
}

export { audienceForRole, descriptionForLabel }
