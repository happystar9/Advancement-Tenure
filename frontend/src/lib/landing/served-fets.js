import initialsFor from '../initials.js'
import { reviewRoleForTeam } from '../fet-forms/shared/can-edit-review-forms.js'

function servedTeams(teams, facultyId) {
  return (teams ?? []).filter(function isServedTeam(team) {
    return Boolean(reviewRoleForTeam('fet_lead', team, facultyId)) && team.isAaCleared !== false
  })
}

function byDueDate(left, right) {
  if (left.dueDate && right.dueDate) {
    return left.dueDate.localeCompare(right.dueDate)
  }

  if (left.dueDate) {
    return -1
  }

  return right.dueDate ? 1 : 0
}

function servedFetItem(team, facultyId, dueDate, isDueOverdue) {
  const roleName = reviewRoleForTeam('fet_lead', team, facultyId)

  return {
    reviewId: String(team.reviewId),
    roleName,
    roleLabel: roleName === 'fet_lead' ? 'Lead' : 'Member',
    name: team.faculty || '',
    initials: initialsFor(team.faculty),
    reviewLabel: team.reviewTypeLabel || '',
    dueDate: dueDate || '',
    isDueOverdue: Boolean(dueDate && isDueOverdue),
  }
}

// dueFor(team) is the date the backend gives for the viewer's current step on that team,
// and isOverdueFor(team) is the backend's overdue flag for that date.
function servedFetItems(teams, facultyId, dueFor = () => '', isOverdueFor = () => false) {
  return servedTeams(teams, facultyId)
    .map((team) => servedFetItem(team, facultyId, dueFor(team), isOverdueFor(team)))
    .sort(byDueDate)
}

function nextServedItem(items) {
  return (items ?? []).find((item) => item.dueDate) ?? null
}

function nextServedDue(items) {
  return nextServedItem(items)?.dueDate || ''
}

export { nextServedDue, nextServedItem, servedFetItems, servedTeams }
