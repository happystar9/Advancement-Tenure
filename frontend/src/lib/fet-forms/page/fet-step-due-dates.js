// Each step lists plain hint lines (strings) and due pills ({ label, date, isExtended, isDone, isOverdue }).
function dueLine(label, date, { isExtended = false, isDone = false, isOverdue = false } = {}) {
  if (!date) {
    return label ? `${label} due: date not set` : 'Due date not set'
  }

  return { label, date, isExtended, isDone, isOverdue }
}

function dossierDueLines(dossierDue, isDossierExtended, isDone, isOverdue) {
  const hint = 'Complete before course observations'

  if (!dossierDue) {
    return [hint]
  }

  return [hint, dueLine('Dossier to FET', dossierDue, { isExtended: isDossierExtended, isDone, isOverdue })]
}

function optionalDue(date, hint, isDone, isOverdue) {
  return [date ? dueLine('', date, { isDone, isOverdue }) : hint]
}

// doneSteps marks steps already finished, so their past dates show as done.
// overdue holds the server's overdue flag for each deadline key; the page never decides overdue itself.
function fetStepDueDates(deadlines = {}, extensions = {}, isDossierExtended = false, doneSteps = {}, overdue = {}) {
  const isOverdue = (key) => Boolean(overdue?.[key])

  return {
    faculty: dossierDueLines(deadlines.dossierDue, isDossierExtended, Boolean(doneSteps.faculty), isOverdue('dossierDue')),
    observation: optionalDue(
      deadlines.observationDue,
      'Complete before comprehensive review',
      Boolean(doneSteps.observation),
      isOverdue('observationDue'),
    ),
    'prepare-comprehensive': ['Complete before comprehensive review'],
    comprehensive: optionalDue(
      deadlines.comprehensiveDue,
      'Complete before recommendation letter',
      Boolean(doneSteps.comprehensive),
      isOverdue('comprehensiveDue'),
    ),
    letter: [dueLine('Letter', deadlines.letterDue, {
      isExtended: Boolean(extensions.letterDue),
      isDone: Boolean(doneSteps.letter),
      isOverdue: isOverdue('letterDue'),
    })],
    packet: [
      dueLine('Responses', deadlines.responseDue, {
        isExtended: Boolean(extensions.responseDue),
        isDone: Boolean(doneSteps.responses),
        isOverdue: isOverdue('responseDue'),
      }),
      dueLine('Packet', deadlines.packetDue, {
        isExtended: Boolean(extensions.packetDue),
        isDone: Boolean(doneSteps.packet),
        isOverdue: isOverdue('packetDue'),
      }),
    ],
  }
}
// Steps the workflow marks done, plus responses once every expected response is in.
function doneStepsFrom(tones = {}, responseChecks = []) {
  const isDone = (stepId) => tones[stepId] === 'done'
  const hasAllResponses = responseChecks.length > 0 && responseChecks.every((check) => check.isChecked)

  return {
    faculty: isDone('faculty'),
    observation: isDone('observation'),
    comprehensive: isDone('comprehensive'),
    letter: isDone('letter'),
    responses: isDone('packet') || hasAllResponses,
    packet: isDone('packet'),
  }
}

export { doneStepsFrom }

export default fetStepDueDates
