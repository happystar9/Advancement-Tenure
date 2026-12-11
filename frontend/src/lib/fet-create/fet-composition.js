export const MIN_TEAM_SIZE = 3
export const EDIT_MIN_TEAM_SIZE = 2

// A new team needs three members. Editing a team can take it down to two, with three kept as a warning.
// Editing also only warns about the division mix, so a smaller team can still be saved.
function sizeRules(count, isEditing) {
  const recommended = { id: 'min-three', label: `At least ${MIN_TEAM_SIZE} members (${count})`, pass: count >= MIN_TEAM_SIZE }

  if (!isEditing) {
    return [recommended]
  }

  return [
    { id: 'min-two', label: `At least ${EDIT_MIN_TEAM_SIZE} members (${count})`, pass: count >= EDIT_MIN_TEAM_SIZE },
    { ...recommended, label: `${MIN_TEAM_SIZE} or more members recommended (${count})`, isWarning: true },
  ]
}

export function checkFetComposition({ members, leadId, candidateDivision, isEditing = false }) {
  const lead = leadId ? members.find((member) => String(member.id) === String(leadId)) ?? null : null

  const rules = [
    ...sizeRules(members.length, isEditing),
    {
      id: 'lead-tenured',
      label: "Lead is tenured and from the candidate's division",
      pass: Boolean(lead && lead.tenured && candidateDivision && lead.division === candidateDivision),
    },
    {
      id: 'same-division',
      label: 'Member from the same division',
      pass: Boolean(candidateDivision) && members.some((member) => member.division === candidateDivision),
      isWarning: isEditing,
    },
    {
      id: 'outside-division',
      label: 'Member from outside the division',
      pass: Boolean(candidateDivision) && members.some((member) => member.division !== candidateDivision),
      isWarning: isEditing,
    },
  ]

  return { isOk: rules.every((rule) => rule.pass || rule.isWarning), rules }
}
