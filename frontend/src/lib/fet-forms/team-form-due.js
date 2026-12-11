// The due date the FET forms show: the letter deadline, or the packet due date when no calendar sets one.
// isOverdue is the server's flag for that same date; the page never decides overdue itself.
function teamFormDue(team) {
  const letterDue = team?.deadlines?.letterDue

  if (letterDue) {
    return { date: letterDue, isOverdue: Boolean(team?.deadlineOverdue?.letterDue) }
  }

  return { date: team?.due || '', isOverdue: Boolean(team?.due && team?.isDueOverdue) }
}

export default teamFormDue
