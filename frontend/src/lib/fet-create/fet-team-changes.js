import { reviewTypeKey } from '../review-types.js'
import { formatDate } from '../format-date.js'
import { reviewLabel } from '../dossier/review-label.js'

function nameFor(id, people) {
  return people.find((person) => String(person.id) === String(id))?.name ?? 'Unknown'
}

function namesFor(ids, people) {
  return ids.map((id) => nameFor(id, people)).join(', ')
}

export function listTeamChanges({ existingTeam, draft, pool }) {
  const roster = existingTeam.roster ?? []
  const people = [...roster, ...pool]
  const originalLead = roster.find((member) => member.role === 'Lead')
  const originalIds = roster.map((member) => String(member.id))
  const changes = []

  if (reviewTypeKey(existingTeam.reviewType) !== reviewTypeKey(draft.reviewType)) {
    changes.push({
      id: 'review-type',
      label: 'Review type',
      from: existingTeam.reviewTypeLabel || reviewLabel(existingTeam.reviewType, existingTeam.targetRank),
      to: reviewLabel(draft.reviewType, existingTeam.targetRank),
    })
  }

  if ((existingTeam.due || '') !== (draft.dueDate || '')) {
    changes.push({
      id: 'due-date',
      label: 'FET packet due',
      from: formatDate(existingTeam.due),
      to: formatDate(draft.dueDate),
    })
  }

  if (String(originalLead?.id ?? '') !== String(draft.leadId)) {
    changes.push({
      id: 'lead',
      label: 'Lead',
      from: originalLead?.name ?? 'None',
      to: nameFor(draft.leadId, people),
    })
  }

  const addedIds = draft.memberIds.filter((id) => !originalIds.includes(id))
  const removedIds = originalIds.filter((id) => !draft.memberIds.includes(id))

  if (addedIds.length > 0) {
    changes.push({ id: 'added', label: 'Added', to: namesFor(addedIds, people) })
  }

  if (removedIds.length > 0) {
    changes.push({ id: 'removed', label: 'Removed', to: namesFor(removedIds, people) })
  }

  return changes
}
